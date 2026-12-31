const PALETTE = [
  "#0f766e",
  "#2563eb",
  "#d97706",
  "#7c3aed",
  "#dc2626",
  "#0891b2",
  "#16a34a",
];

const state = {
  warga: [],
  laporan: [],
  analytics: null,
};

function escapeHtml(value) {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function formatRupiah(num) {
  return new Intl.NumberFormat("id-ID", {
    style: "currency",
    currency: "IDR",
    maximumFractionDigits: 0,
  }).format(Number(num) || 0);
}

function showToast(message, type = "success") {
  const container = document.getElementById("toastContainer");
  const el = document.createElement("div");
  el.className = `toast ${type}`;
  el.textContent = message;
  container.appendChild(el);
  setTimeout(() => el.remove(), 3500);
}

async function apiFetch(url, options = {}) {
  const res = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const data = await res.json();
  if (!res.ok) {
    throw new Error(data.error || "Terjadi kesalahan pada server.");
  }
  return data;
}

function statusBadgeClass(status) {
  const map = {
    Selesai: "badge-success",
    Aktif: "badge-success",
    Mampu: "badge-success",
    Diproses: "badge-info",
    Menengah: "badge-info",
    Baru: "badge-warning",
    Sedang: "badge-warning",
    Pindah: "badge-warning",
    "Pra-Sejahtera": "badge-danger",
    Tinggi: "badge-danger",
    Ditolak: "badge-danger",
    Meninggal: "badge-neutral",
    Rendah: "badge-neutral",
  };
  return map[status] || "badge-neutral";
}

function renderBarList(container, items, colorOffset = 0) {
  if (!items || items.length === 0) {
    container.innerHTML = `<p class="muted-sm">Belum ada data untuk ditampilkan.</p>`;
    return;
  }
  const maxVal = Math.max(...items.map((i) => i.count), 1);
  const total = items.reduce((acc, i) => acc + i.count, 0) || 1;

  container.innerHTML = `
    <div class="bar-list">
      ${items
        .map((item, idx) => {
          const pct = Math.round((item.count / maxVal) * 100);
          const share = Math.round((item.count / total) * 100);
          const color = PALETTE[(idx + colorOffset) % PALETTE.length];
          return `
            <div class="bar-row">
              <div class="bar-label-row">
                <span>${escapeHtml(item.label)}</span>
                <strong>${item.count} (${share}%)</strong>
              </div>
              <div class="bar-track">
                <div class="bar-fill" style="width:${pct}%;background:${color};"></div>
              </div>
            </div>
          `;
        })
        .join("")}
    </div>
  `;
}

function renderDonutChart(container, items) {
  if (!items || items.length === 0) {
    container.innerHTML = `<p class="muted-sm">Belum ada laporan untuk ditampilkan.</p>`;
    return;
  }
  const total = items.reduce((sum, i) => sum + i.count, 0) || 1;
  const radius = 58;
  const circumference = 2 * Math.PI * radius;
  let cumulative = 0;

  const segments = items
    .map((item, idx) => {
      const fraction = item.count / total;
      const dash = fraction * circumference;
      const offset = -cumulative * circumference;
      cumulative += fraction;
      const color = PALETTE[idx % PALETTE.length];
      return `
        <circle
          cx="78"
          cy="78"
          r="${radius}"
          fill="transparent"
          stroke="${color}"
          stroke-width="22"
          stroke-dasharray="${dash} ${circumference - dash}"
          stroke-dashoffset="${offset}"
          transform="rotate(-90 78 78)"
        />
      `;
    })
    .join("");

  const legend = items
    .map((item, idx) => {
      const color = PALETTE[idx % PALETTE.length];
      const pct = Math.round((item.count / total) * 100);
      return `
        <div class="legend-item">
          <div class="legend-left">
            <span class="legend-dot" style="background:${color}"></span>
            <span>${escapeHtml(item.label)}</span>
          </div>
          <strong>${item.count} (${pct}%)</strong>
        </div>
      `;
    })
    .join("");

  container.innerHTML = `
    <div class="donut-wrap">
      <svg width="156" height="156" viewBox="0 0 156 156" aria-label="Grafik Donat Kategori">
        ${segments}
        <text x="78" y="74" text-anchor="middle" font-size="22" font-weight="700" fill="#0f172a">${total}</text>
        <text x="78" y="93" text-anchor="middle" font-size="11" fill="#64748b">Laporan</text>
      </svg>
      <div class="donut-legend">${legend}</div>
    </div>
  `;
}

function renderTrendChart(container, items) {
  if (!items || items.length === 0) {
    container.innerHTML = `<p class="muted-sm">Belum ada data tren bulanan.</p>`;
    return;
  }

  const width = 460;
  const height = 210;
  const padL = 36;
  const padR = 16;
  const padT = 18;
  const padB = 34;
  const innerW = width - padL - padR;
  const innerH = height - padT - padB;
  const maxVal = Math.max(...items.map((d) => d.total), 4);

  const stepX = items.length > 1 ? innerW / (items.length - 1) : 0;
  const toX = (i) => (items.length > 1 ? padL + i * stepX : padL + innerW / 2);
  const toY = (val) => padT + innerH - (val / maxVal) * innerH;

  const totalPoints = items.map((d, i) => `${toX(i)},${toY(d.total)}`).join(" ");
  const selesaiPoints = items.map((d, i) => `${toX(i)},${toY(d.selesai)}`).join(" ");

  const gridLines = [0, Math.ceil(maxVal / 2), maxVal]
    .map((val) => {
      const y = toY(val);
      return `
        <line x1="${padL}" y1="${y}" x2="${width - padR}" y2="${y}" stroke="#e2e8f0" stroke-dasharray="3 3" />
        <text x="${padL - 8}" y="${y + 4}" text-anchor="end" font-size="10" fill="#64748b">${val}</text>
      `;
    })
    .join("");

  const dotsAndLabels = items
    .map((d, i) => {
      const x = toX(i);
      const yTotal = toY(d.total);
      const ySelesai = toY(d.selesai);
      return `
        <circle cx="${x}" cy="${yTotal}" r="4.5" fill="#2563eb"><title>${escapeHtml(d.bulan)}: ${d.total} total</title></circle>
        <circle cx="${x}" cy="${ySelesai}" r="4.5" fill="#0f766e"><title>${escapeHtml(d.bulan)}: ${d.selesai} selesai</title></circle>
        <text x="${x}" y="${height - 10}" text-anchor="middle" font-size="10" fill="#64748b">${escapeHtml(d.bulan.slice(2))}</text>
      `;
    })
    .join("");

  container.innerHTML = `
    <svg viewBox="0 0 ${width} ${height}" style="width:100%;height:auto;" aria-label="Grafik Tren Bulanan">
      ${gridLines}
      <polyline fill="none" stroke="#2563eb" stroke-width="2.5" points="${totalPoints}" />
      <polyline fill="none" stroke="#0f766e" stroke-width="2.5" points="${selesaiPoints}" />
      ${dotsAndLabels}
    </svg>
    <div style="display:flex;gap:16px;font-size:0.8rem;margin-top:4px;">
      <span style="display:flex;align-items:center;gap:6px;"><span class="legend-dot" style="background:#2563eb"></span>Total Laporan</span>
      <span style="display:flex;align-items:center;gap:6px;"><span class="legend-dot" style="background:#0f766e"></span>Selesai</span>
    </div>
  `;
}

function renderWilayahChart(container, items) {
  if (!items || items.length === 0) {
    container.innerHTML = `<p class="muted-sm">Belum ada data wilayah.</p>`;
    return;
  }
  const maxVal = Math.max(...items.map((x) => Math.max(x.warga, x.laporan)), 1);

  container.innerHTML = `
    <div class="bar-list">
      ${items
        .map((row) => {
          const wPct = Math.round((row.warga / maxVal) * 100);
          const lPct = Math.round((row.laporan / maxVal) * 100);
          return `
            <div class="bar-row">
              <div class="bar-label-row">
                <strong>${escapeHtml(row.label)}</strong>
                <span class="muted-sm">${row.warga} warga &bull; ${row.laporan} laporan</span>
              </div>
              <div style="display:grid;gap:4px;">
                <div class="bar-track" title="Warga Aktif: ${row.warga}">
                  <div class="bar-fill" style="width:${wPct}%;background:#0f766e;"></div>
                </div>
                <div class="bar-track" title="Jumlah Laporan: ${row.laporan}">
                  <div class="bar-fill" style="width:${lPct}%;background:#2563eb;"></div>
                </div>
              </div>
            </div>
          `;
        })
        .join("")}
      <div style="display:flex;gap:16px;font-size:0.8rem;margin-top:4px;">
        <span style="display:flex;align-items:center;gap:6px;"><span class="legend-dot" style="background:#0f766e"></span>Warga Aktif</span>
        <span style="display:flex;align-items:center;gap:6px;"><span class="legend-dot" style="background:#2563eb"></span>Laporan Warga</span>
      </div>
    </div>
  `;
}

function populateRegionFilters(filters) {
  const rwSelect = document.getElementById("filterAnalyticsRW");
  const rtSelect = document.getElementById("filterAnalyticsRT");
  const wargaRtSelect = document.getElementById("filterWargaRT");

  const currentRW = rwSelect.value;
  const currentRT = rtSelect.value;
  const currentWargaRT = wargaRtSelect.value;

  rwSelect.innerHTML = `<option value="">Semua RW</option>` +
    filters.rw_options.map((rw) => `<option value="${escapeHtml(rw)}">RW ${escapeHtml(rw)}</option>`).join("");
  rtSelect.innerHTML = `<option value="">Semua RT</option>` +
    filters.rt_options.map((rt) => `<option value="${escapeHtml(rt)}">RT ${escapeHtml(rt)}</option>`).join("");
  wargaRtSelect.innerHTML = `<option value="">Semua RT</option>` +
    filters.rt_options.map((rt) => `<option value="${escapeHtml(rt)}">RT ${escapeHtml(rt)}</option>`).join("");

  rwSelect.value = currentRW;
  rtSelect.value = currentRT;
  wargaRtSelect.value = currentWargaRT;
}

function renderAnalytics(data) {
  state.analytics = data;
  const s = data.summary;

  document.getElementById("kpiGrid").innerHTML = `
    <div class="kpi-card">
      <div class="kpi-label">Total Warga Aktif</div>
      <div class="kpi-value">${s.total_warga_aktif}</div>
      <div class="kpi-sub">L: ${s.laki_laki} &bull; P: ${s.perempuan} &bull; Rata-rata usia ${s.rata_rata_usia} th</div>
    </div>
    <div class="kpi-card warning">
      <div class="kpi-label">Warga Pra-Sejahtera</div>
      <div class="kpi-value">${s.pra_sejahtera_count}</div>
      <div class="kpi-sub">Lansia (60+): ${s.lansia_count} &bull; Rata-rata gaji ${formatRupiah(s.rata_rata_penghasilan)}</div>
    </div>
    <div class="kpi-card accent">
      <div class="kpi-label">Total Laporan Warga</div>
      <div class="kpi-value">${s.total_laporan}</div>
      <div class="kpi-sub">Baru: ${s.laporan_baru} &bull; Diproses: ${s.laporan_diproses} &bull; Prioritas Tinggi Aktif: ${s.prioritas_tinggi_aktif}</div>
    </div>
    <div class="kpi-card success">
      <div class="kpi-label">Tingkat Penyelesaian</div>
      <div class="kpi-value">${s.tingkat_penyelesaian}%</div>
      <div class="kpi-sub">${s.laporan_selesai} laporan selesai &bull; Rata-rata ${s.rata_rata_hari_selesai} hari</div>
    </div>
  `;

  const insightList = document.getElementById("insightList");
  insightList.innerHTML = data.insights.length
    ? data.insights.map((text) => `<li>${escapeHtml(text)}</li>`).join("")
    : `<li>Belum ada cukup data untuk menghasilkan insight.</li>`;

  renderTrendChart(document.getElementById("chartTrenBulanan"), data.charts.tren_bulanan);
  renderDonutChart(document.getElementById("chartKategoriLaporan"), data.charts.laporan_kategori);
  renderWilayahChart(document.getElementById("chartWilayah"), data.charts.distribusi_wilayah);
  renderBarList(document.getElementById("chartUsia"), data.charts.distribusi_usia, 1);

  const sosialBox = document.getElementById("chartSosial");
  sosialBox.innerHTML = `<div class="split-charts"><div id="subEkonomi"></div><div id="subPendidikan"></div></div>`;
  document.getElementById("subEkonomi").innerHTML = `<div class="subchart-title">Status Ekonomi</div><div id="barsEkonomi"></div>`;
  document.getElementById("subPendidikan").innerHTML = `<div class="subchart-title">Pendidikan Terakhir</div><div id="barsPendidikan"></div>`;
  renderBarList(document.getElementById("barsEkonomi"), data.charts.status_ekonomi, 2);
  renderBarList(document.getElementById("barsPendidikan"), data.charts.pendidikan, 0);

  const pkBox = document.getElementById("chartPekerjaanStatus");
  pkBox.innerHTML = `<div class="split-charts"><div id="subStatusLap"></div><div id="subPekerjaan"></div></div>`;
  document.getElementById("subStatusLap").innerHTML = `<div class="subchart-title">Status Laporan</div><div id="barsStatusLap"></div>`;
  document.getElementById("subPekerjaan").innerHTML = `<div class="subchart-title">Pekerjaan Terbanyak</div><div id="barsPekerjaan"></div>`;
  renderBarList(document.getElementById("barsStatusLap"), data.charts.laporan_status, 5);
  renderBarList(document.getElementById("barsPekerjaan"), data.charts.pekerjaan.slice(0, 5), 3);

  populateRegionFilters(data.filters);
}

function renderWargaTable(items) {
  state.warga = items;
  document.getElementById("wargaCountText").textContent = `Menampilkan ${items.length} data warga`;
  const tbody = document.getElementById("wargaTableBody");

  if (!items.length) {
    tbody.innerHTML = `<tr><td colspan="9" class="muted" style="text-align:center;padding:24px;">Tidak ada data warga yang sesuai filter.</td></tr>`;
    return;
  }

  tbody.innerHTML = items
    .map(
      (w) => `
        <tr>
          <td><span class="cell-main">${escapeHtml(w.nik)}</span></td>
          <td>
            <div class="cell-main">${escapeHtml(w.nama_lengkap)}</div>
            <div class="cell-sub">${escapeHtml(w.status_perkawinan)}</div>
          </td>
          <td>
            <div>${escapeHtml(w.jenis_kelamin)}</div>
            <div class="cell-sub">${w.usia ?? "-"} th (${escapeHtml(w.kelompok_usia)})</div>
          </td>
          <td>
            <div class="cell-main">RT ${escapeHtml(w.rt)} / RW ${escapeHtml(w.rw)}</div>
            <div class="cell-sub">${escapeHtml(w.alamat)}</div>
          </td>
          <td>
            <div>${escapeHtml(w.pendidikan)}</div>
            <div class="cell-sub">${escapeHtml(w.pekerjaan)}</div>
          </td>
          <td>${formatRupiah(w.penghasilan_bulanan)}</td>
          <td><span class="badge ${statusBadgeClass(w.status_ekonomi)}">${escapeHtml(w.status_ekonomi)}</span></td>
          <td><span class="badge ${statusBadgeClass(w.status_kependudukan)}">${escapeHtml(w.status_kependudukan)}</span></td>
          <td class="no-print">
            <div class="action-group">
              <button class="btn btn-secondary btn-sm" onclick="openEditWarga(${w.id})">Edit</button>
              <button class="btn btn-danger btn-sm" onclick="removeWarga(${w.id})">Hapus</button>
            </div>
          </td>
        </tr>
      `
    )
    .join("");
}

function renderLaporanTable(items) {
  state.laporan = items;
  document.getElementById("laporanCountText").textContent = `Menampilkan ${items.length} laporan warga`;
  const tbody = document.getElementById("laporanTableBody");

  if (!items.length) {
    tbody.innerHTML = `<tr><td colspan="7" class="muted" style="text-align:center;padding:24px;">Tidak ada laporan yang sesuai filter.</td></tr>`;
    return;
  }

  tbody.innerHTML = items
    .map(
      (l) => `
        <tr>
          <td>
            <div class="cell-main">${escapeHtml(l.kode_laporan)}</div>
            <div class="cell-sub">${escapeHtml(l.tanggal_laporan)}</div>
          </td>
          <td style="max-width:300px;">
            <div class="cell-main">${escapeHtml(l.judul)}</div>
            <div class="cell-sub">${escapeHtml(l.deskripsi)}</div>
          </td>
          <td><span class="badge badge-neutral">${escapeHtml(l.kategori)}</span></td>
          <td>
            <div class="cell-main">${escapeHtml(l.nama_pelapor || "Anonim / Umum")}</div>
            <div class="cell-sub">RT ${escapeHtml(l.rt)} / RW ${escapeHtml(l.rw)}</div>
          </td>
          <td><span class="badge ${statusBadgeClass(l.prioritas)}">${escapeHtml(l.prioritas)}</span></td>
          <td>
            <span class="badge ${statusBadgeClass(l.status)}">${escapeHtml(l.status)}</span>
            ${l.tanggal_selesai ? `<div class="cell-sub">Selesai: ${escapeHtml(l.tanggal_selesai)}</div>` : ""}
          </td>
          <td class="no-print">
            <div class="action-group">
              <select aria-label="Ubah status ${escapeHtml(l.kode_laporan)}" onchange="quickStatusLaporan(${l.id}, this.value)">
                <option value="Baru" ${l.status === "Baru" ? "selected" : ""}>Baru</option>
                <option value="Diproses" ${l.status === "Diproses" ? "selected" : ""}>Diproses</option>
                <option value="Selesai" ${l.status === "Selesai" ? "selected" : ""}>Selesai</option>
                <option value="Ditolak" ${l.status === "Ditolak" ? "selected" : ""}>Ditolak</option>
              </select>
              <button class="btn btn-secondary btn-sm" onclick="openEditLaporan(${l.id})">Edit</button>
              <button class="btn btn-danger btn-sm" onclick="removeLaporan(${l.id})">Hapus</button>
            </div>
          </td>
        </tr>
      `
    )
    .join("");
}

async function loadAnalytics() {
  const rw = document.getElementById("filterAnalyticsRW").value;
  const rt = document.getElementById("filterAnalyticsRT").value;
  const params = new URLSearchParams();
  if (rw) params.set("rw", rw);
  if (rt) params.set("rt", rt);
  const data = await apiFetch(`/api/analytics?${params.toString()}`);
  renderAnalytics(data);
}

async function loadWarga() {
  const params = new URLSearchParams({
    search: document.getElementById("searchWarga").value,
    rt: document.getElementById("filterWargaRT").value,
    status_ekonomi: document.getElementById("filterWargaEkonomi").value,
    status_kependudukan: document.getElementById("filterWargaStatus").value,
  });
  const data = await apiFetch(`/api/warga?${params.toString()}`);
  renderWargaTable(data.items);
  populatePelaporDropdown();
}

async function loadLaporan() {
  const params = new URLSearchParams({
    search: document.getElementById("searchLaporan").value,
    kategori: document.getElementById("filterLaporanKategori").value,
    status: document.getElementById("filterLaporanStatus").value,
    prioritas: document.getElementById("filterLaporanPrioritas").value,
  });
  const data = await apiFetch(`/api/laporan?${params.toString()}`);
  renderLaporanTable(data.items);
}

function populatePelaporDropdown() {
  const select = document.getElementById("laporanWargaId");
  const current = select.value;
  select.innerHTML =
    `<option value="">-- Anonim / Umum --</option>` +
    state.warga
      .map((w) => `<option value="${w.id}">${escapeHtml(w.nama_lengkap)} (RT ${escapeHtml(w.rt)}/RW ${escapeHtml(w.rw)})</option>`)
      .join("");
  select.value = current;
}

async function refreshAll() {
  try {
    await Promise.all([loadAnalytics(), loadWarga(), loadLaporan()]);
  } catch (err) {
    showToast(err.message, "error");
  }
}

function openModal(id) {
  document.getElementById(id).hidden = false;
}

function closeModal(id) {
  document.getElementById(id).hidden = true;
}

function openAddWarga() {
  document.getElementById("modalWargaTitle").textContent = "Tambah Data Warga";
  document.getElementById("formWarga").reset();
  document.getElementById("wargaId").value = "";
  document.getElementById("wargaPenghasilan").value = "0";
  openModal("modalWarga");
}

window.openEditWarga = function (id) {
  const w = state.warga.find((item) => item.id === id);
  if (!w) return;
  document.getElementById("modalWargaTitle").textContent = "Edit Data Warga";
  document.getElementById("wargaId").value = w.id;
  document.getElementById("wargaNik").value = w.nik;
  document.getElementById("wargaNama").value = w.nama_lengkap;
  document.getElementById("wargaJK").value = w.jenis_kelamin;
  document.getElementById("wargaTglLahir").value = w.tanggal_lahir;
  document.getElementById("wargaRT").value = w.rt;
  document.getElementById("wargaRW").value = w.rw;
  document.getElementById("wargaAlamat").value = w.alamat;
  document.getElementById("wargaPendidikan").value = w.pendidikan;
  document.getElementById("wargaPekerjaan").value = w.pekerjaan;
  document.getElementById("wargaKawin").value = w.status_perkawinan;
  document.getElementById("wargaPenghasilan").value = w.penghasilan_bulanan;
  document.getElementById("wargaEkonomi").value = w.status_ekonomi;
  document.getElementById("wargaStatus").value = w.status_kependudukan;
  openModal("modalWarga");
};

window.removeWarga = async function (id) {
  if (!confirm("Yakin ingin menghapus data warga ini?")) return;
  try {
    await apiFetch(`/api/warga/${id}`, { method: "DELETE" });
    showToast("Data warga berhasil dihapus.");
    await refreshAll();
  } catch (err) {
    showToast(err.message, "error");
  }
};

function openAddLaporan() {
  document.getElementById("modalLaporanTitle").textContent = "Buat Laporan Warga";
  document.getElementById("formLaporan").reset();
  document.getElementById("laporanId").value = "";
  document.getElementById("laporanTanggal").value = new Date().toISOString().slice(0, 10);
  document.getElementById("laporanPrioritas").value = "Sedang";
  document.getElementById("laporanStatus").value = "Baru";
  openModal("modalLaporan");
}

window.openEditLaporan = function (id) {
  const l = state.laporan.find((item) => item.id === id);
  if (!l) return;
  document.getElementById("modalLaporanTitle").textContent = `Edit Laporan ${l.kode_laporan}`;
  document.getElementById("laporanId").value = l.id;
  document.getElementById("laporanJudul").value = l.judul;
  document.getElementById("laporanKategori").value = l.kategori;
  document.getElementById("laporanPrioritas").value = l.prioritas;
  document.getElementById("laporanWargaId").value = l.warga_id || "";
  document.getElementById("laporanStatus").value = l.status;
  document.getElementById("laporanRT").value = l.rt;
  document.getElementById("laporanRW").value = l.rw;
  document.getElementById("laporanTanggal").value = l.tanggal_laporan;
  document.getElementById("laporanDeskripsi").value = l.deskripsi;
  openModal("modalLaporan");
};

window.quickStatusLaporan = async function (id, newStatus) {
  try {
    await apiFetch(`/api/laporan/${id}`, {
      method: "PATCH",
      body: JSON.stringify({ status: newStatus }),
    });
    showToast(`Status laporan diperbarui ke "${newStatus}".`);
    await refreshAll();
  } catch (err) {
    showToast(err.message, "error");
  }
};

window.removeLaporan = async function (id) {
  if (!confirm("Yakin ingin menghapus laporan ini?")) return;
  try {
    await apiFetch(`/api/laporan/${id}`, { method: "DELETE" });
    showToast("Laporan berhasil dihapus.");
    await refreshAll();
  } catch (err) {
    showToast(err.message, "error");
  }
};

function setupEventListeners() {
  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
      document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
      btn.classList.add("active");
      document.getElementById(`tab-${btn.dataset.tab}`).classList.add("active");
    });
  });

  document.querySelectorAll("[data-close]").forEach((el) => {
    el.addEventListener("click", () => closeModal(el.dataset.close));
  });

  document.getElementById("btnRefresh").addEventListener("click", refreshAll);
  document.getElementById("btnPrint").addEventListener("click", () => window.print());
  document.getElementById("btnAddWarga").addEventListener("click", openAddWarga);
  document.getElementById("btnAddLaporan").addEventListener("click", openAddLaporan);

  ["filterAnalyticsRW", "filterAnalyticsRT"].forEach((id) => {
    document.getElementById(id).addEventListener("change", loadAnalytics);
  });

  ["searchWarga", "filterWargaRT", "filterWargaEkonomi", "filterWargaStatus"].forEach((id) => {
    const evt = id === "searchWarga" ? "input" : "change";
    document.getElementById(id).addEventListener(evt, loadWarga);
  });

  ["searchLaporan", "filterLaporanKategori", "filterLaporanStatus", "filterLaporanPrioritas"].forEach((id) => {
    const evt = id === "searchLaporan" ? "input" : "change";
    document.getElementById(id).addEventListener(evt, loadLaporan);
  });

  document.getElementById("formWarga").addEventListener("submit", async (e) => {
    e.preventDefault();
    const id = document.getElementById("wargaId").value;
    const payload = {
      nik: document.getElementById("wargaNik").value,
      nama_lengkap: document.getElementById("wargaNama").value,
      jenis_kelamin: document.getElementById("wargaJK").value,
      tanggal_lahir: document.getElementById("wargaTglLahir").value,
      rt: document.getElementById("wargaRT").value,
      rw: document.getElementById("wargaRW").value,
      alamat: document.getElementById("wargaAlamat").value,
      pendidikan: document.getElementById("wargaPendidikan").value,
      pekerjaan: document.getElementById("wargaPekerjaan").value,
      status_perkawinan: document.getElementById("wargaKawin").value,
      penghasilan_bulanan: Number(document.getElementById("wargaPenghasilan").value),
      status_ekonomi: document.getElementById("wargaEkonomi").value,
      status_kependudukan: document.getElementById("wargaStatus").value,
    };
    try {
      if (id) {
        await apiFetch(`/api/warga/${id}`, { method: "PUT", body: JSON.stringify(payload) });
        showToast("Data warga berhasil diperbarui.");
      } else {
        await apiFetch("/api/warga", { method: "POST", body: JSON.stringify(payload) });
        showToast("Data warga berhasil ditambahkan.");
      }
      closeModal("modalWarga");
      await refreshAll();
    } catch (err) {
      showToast(err.message, "error");
    }
  });

  document.getElementById("formLaporan").addEventListener("submit", async (e) => {
    e.preventDefault();
    const id = document.getElementById("laporanId").value;
    const payload = {
      judul: document.getElementById("laporanJudul").value,
      kategori: document.getElementById("laporanKategori").value,
      prioritas: document.getElementById("laporanPrioritas").value,
      warga_id: document.getElementById("laporanWargaId").value || null,
      status: document.getElementById("laporanStatus").value,
      rt: document.getElementById("laporanRT").value,
      rw: document.getElementById("laporanRW").value,
      tanggal_laporan: document.getElementById("laporanTanggal").value,
      deskripsi: document.getElementById("laporanDeskripsi").value,
    };
    try {
      if (id) {
        await apiFetch(`/api/laporan/${id}`, { method: "PUT", body: JSON.stringify(payload) });
        showToast("Laporan warga berhasil diperbarui.");
      } else {
        await apiFetch("/api/laporan", { method: "POST", body: JSON.stringify(payload) });
        showToast("Laporan warga berhasil dibuat.");
      }
      closeModal("modalLaporan");
      await refreshAll();
    } catch (err) {
      showToast(err.message, "error");
    }
  });
}

document.addEventListener("DOMContentLoaded", () => {
  setupEventListeners();
  refreshAll();
});
