/* DeliverWise shared frontend helpers */

const API_BASE = "";
const DATASET_KEY = "deliverwise_dataset_ready";
/** Nav unlocks only after an upload in this browser tab/session — not from a leftover server file. */
const SESSION_UPLOAD_KEY = "deliverwise_session_uploaded";

function formatNumber(value, digits = 0) {
  return Number(value).toLocaleString("en-IN", {
    maximumFractionDigits: digits,
    minimumFractionDigits: digits,
  });
}

function formatBytes(bytes) {
  if (!bytes && bytes !== 0) return "—";
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

function refreshIcons() {
  if (window.lucide && typeof window.lucide.createIcons === "function") {
    window.lucide.createIcons();
  }
}

function qs(params) {
  const clean = {};
  Object.entries(params || {}).forEach(([key, value]) => {
    if (value && value !== "All") clean[key] = value;
  });
  return new URLSearchParams(clean).toString();
}

async function apiGet(path, params = {}) {
  const query = qs(params);
  const url = query ? `${API_BASE}${path}?${query}` : `${API_BASE}${path}`;
  const res = await fetch(url);
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(typeof err.detail === "string" ? err.detail : "Request failed");
  }
  return res.json();
}

async function apiPost(path, body) {
  const res = await fetch(`${API_BASE}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(typeof err.detail === "string" ? err.detail : "Request failed");
  }
  return res.json();
}

function hasSessionUpload() {
  return sessionStorage.getItem(SESSION_UPLOAD_KEY) === "1";
}

function markSessionUpload() {
  sessionStorage.setItem(SESSION_UPLOAD_KEY, "1");
}

function setDatasetReady(ready, predictionAvailable = true) {
  // Nav is session-gated: server may already have a file, but links stay hidden until upload this visit.
  const unlocked = !!ready && hasSessionUpload();
  if (unlocked) localStorage.setItem(DATASET_KEY, "1");
  else localStorage.removeItem(DATASET_KEY);
  document.body.classList.toggle("dataset-ready", unlocked);
  document.body.classList.toggle("prediction-ready", unlocked && !!predictionAvailable);
  const predictNav = document.getElementById("nav-predict");
  if (predictNav) {
    predictNav.classList.toggle("nav-disabled", unlocked && !predictionAvailable);
    predictNav.title = predictionAvailable
      ? ""
      : "Prediction unavailable — required features missing in this dataset";
  }
}

async function syncDatasetGate() {
  try {
    const status = await apiGet("/api/dataset/status");
    setDatasetReady(!!status.ready, status.prediction_available !== false);
    return { ...status, session_uploaded: hasSessionUpload() };
  } catch (err) {
    setDatasetReady(false, true);
    return { ready: false, session_uploaded: hasSessionUpload() };
  }
}

async function requireDatasetOrRedirect() {
  const status = await syncDatasetGate();
  if (!status.ready || !hasSessionUpload()) {
    window.location.href = "/#upload";
    return false;
  }
  return true;
}

function fillSelect(selectEl, values, includeAll = true) {
  const current = selectEl.value;
  selectEl.innerHTML = "";
  if (includeAll) {
    const opt = document.createElement("option");
    opt.value = "All";
    opt.textContent = "All";
    selectEl.appendChild(opt);
  }
  values.forEach((v) => {
    const opt = document.createElement("option");
    opt.value = v;
    opt.textContent = v;
    selectEl.appendChild(opt);
  });
  if ([...selectEl.options].some((o) => o.value === current)) {
    selectEl.value = current;
  }
}

function animateCount(el, target, opts = {}) {
  const duration = opts.duration || 900;
  const prefix = opts.prefix || "";
  const suffix = opts.suffix || "";
  const digits = opts.digits ?? 0;
  const start = performance.now();
  const from = 0;

  function frame(now) {
    const t = Math.min(1, (now - start) / duration);
    const eased = 1 - Math.pow(1 - t, 3);
    const value = from + (target - from) * eased;
    el.textContent = prefix + formatNumber(value, digits) + suffix;
    if (t < 1) requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
}

const chartLayoutBase = {
  font: { family: "Inter, system-ui, sans-serif", color: "#6F6A63", size: 12 },
  title: { font: { family: "Poppins, system-ui, sans-serif", size: 15, color: "#1B2430" } },
  margin: { t: 52, b: 48, l: 48, r: 24 },
  paper_bgcolor: "rgba(0,0,0,0)",
  plot_bgcolor: "rgba(0,0,0,0)",
  legend: { orientation: "h", y: -0.18 },
};

const CHART = {
  revenue: "#4A6FA5",
  orders: "#6D8FB5",
  delays: "#B8956C",
  satisfaction: "#5F8F6B",
  prediction: "#6B7A95",
  neutral: "#8A847A",
  palette: ["#4A6FA5", "#6D8FB5", "#B8956C", "#5F8F6B", "#6B7A95", "#8A847A"],
};

function plotPie(divId, labels, values, title) {
  Plotly.newPlot(
    divId,
    [
      {
        labels,
        values,
        type: "pie",
        hole: 0.42,
        textinfo: "label+percent",
        marker: { colors: CHART.palette },
      },
    ],
    { ...chartLayoutBase, title: { ...chartLayoutBase.title, text: title }, showlegend: false },
    { responsive: true, displayModeBar: false }
  );
}

function plotLine(divId, labels, values, title) {
  Plotly.newPlot(
    divId,
    [
      {
        x: labels,
        y: values,
        type: "scatter",
        mode: "lines+markers",
        line: { color: CHART.revenue, width: 2.5 },
        marker: { size: 5, color: CHART.orders },
        fill: "tozeroy",
        fillcolor: "rgba(74, 111, 165, 0.08)",
      },
    ],
    {
      ...chartLayoutBase,
      title: { ...chartLayoutBase.title, text: title },
      yaxis: { title: "Revenue (₹)", gridcolor: "#E6E0D6" },
      xaxis: { gridcolor: "#F3EBE0" },
    },
    { responsive: true, displayModeBar: false }
  );
}

function showChartUnavailable(divId, message) {
  const el = document.getElementById(divId);
  if (!el) return;
  if (window.Plotly) {
    try {
      Plotly.purge(divId);
    } catch (err) {
      /* ignore */
    }
  }
  el.innerHTML = `<div class="chart-unavailable">${message || "This chart is unavailable for the current dataset."}</div>`;
}

function setKpiValue(el, value, opts = {}) {
  if (!el) return;
  if (value === null || value === undefined || Number.isNaN(Number(value))) {
    el.textContent = "Not available";
    el.classList.add("kpi-na");
    return;
  }
  el.classList.remove("kpi-na");
  animateCount(el, value, opts);
}

function showUploadMeta(meta) {
  const box = document.getElementById("upload-success");
  if (!box) return;
  box.classList.add("visible");
  document.getElementById("meta-name").textContent = meta.filename || "dataset";
  document.getElementById("meta-rows").textContent = formatNumber(meta.rows || 0);
  document.getElementById("meta-columns").textContent = formatNumber(meta.columns || 0);
  const missing =
    meta.profile?.missing_cells ?? meta.missing_values ?? meta.missing_cells ?? 0;
  document.getElementById("meta-missing").textContent = formatNumber(missing);
  document.getElementById("meta-size").textContent = formatBytes(meta.file_size_bytes);
  document.getElementById("meta-status").textContent = meta.status || "Ready for Analysis";

  const caps = meta.available_data || meta.capabilities?.available_data || [];
  const capList = document.getElementById("capability-list");
  if (capList) {
    capList.innerHTML = caps
      .map(
        (c) => `
      <div class="capability-chip ${c.available ? "" : "unavailable"}">
        <span class="dot"></span>
        <span>${c.label}${c.available ? "" : " — unavailable"}</span>
      </div>`
      )
      .join("");
  }

  const mapList = document.getElementById("mapping-list");
  if (mapList) {
    const mappings = meta.mappings || [];
    mapList.innerHTML = mappings.length
      ? mappings
          .map(
            (m) =>
              `<li><span class="tag">Detected</span> <code>${m.original}</code> → <strong>${m.mapped_to}</strong></li>`
          )
          .join("")
      : "<li>No controlled aliases matched — using columns already named for DeliverWise where present.</li>";
  }

  const derivedList = document.getElementById("derived-list");
  if (derivedList) {
    const derived = meta.derived || [];
    derivedList.innerHTML = derived.length
      ? derived
          .map(
            (d) =>
              `<li><span class="tag derived">Derived</span> <strong>${d.feature}</strong> from ${d.source}</li>`
          )
          .join("")
      : "<li>No features needed derivation for this file.</li>";
  }

  const note = document.getElementById("prediction-ready-note");
  if (note) {
    if (meta.prediction_available) {
      note.classList.remove("warn");
      note.textContent =
        "Prediction ready — all 10 required features are available after mapping/derivation.";
    } else {
      note.classList.add("warn");
      const missingFeat = (meta.prediction_features_missing || []).join(", ") || "required fields";
      note.textContent = `Prediction unavailable — missing: ${missingFeat}. Analytics, Recommendations, and Report remain available where supported.`;
    }
  }

  refreshIcons();
}

function isAllowedUpload(file) {
  const name = (file?.name || "").toLowerCase();
  return name.endsWith(".csv") || name.endsWith(".xlsx") || name.endsWith(".json");
}

function uploadWithProgress(file, onProgress) {
  return new Promise((resolve, reject) => {
    const xhr = new XMLHttpRequest();
    xhr.open("POST", "/api/dataset/upload");
    xhr.upload.onprogress = (e) => {
      if (e.lengthComputable && onProgress) {
        onProgress(Math.round((e.loaded / e.total) * 100));
      }
    };
    xhr.onload = () => {
      let data = {};
      try {
        data = JSON.parse(xhr.responseText || "{}");
      } catch (err) {
        data = {};
      }
      if (xhr.status >= 200 && xhr.status < 300) resolve(data);
      else reject(new Error(data.detail || "Upload failed"));
    };
    xhr.onerror = () => reject(new Error("Network error during upload"));
    const form = new FormData();
    form.append("file", file);
    xhr.send(form);
  });
}

async function uploadDatasetFile(file) {
  const errorEl = document.getElementById("upload-error");
  if (errorEl) errorEl.textContent = "";
  if (!file) return;
  if (!isAllowedUpload(file)) {
    if (errorEl) errorEl.textContent = "Please select a CSV, XLSX, or JSON file.";
    return;
  }

  document.getElementById("upload-success")?.classList.remove("visible");
  setUploadProgress(true, 8, "Profiling & mapping columns…");

  const data = await uploadWithProgress(file, (pct) => {
    const mapped = 8 + Math.round(pct * 0.88);
    setUploadProgress(true, mapped, `Uploading… ${pct}%`);
  });

  setUploadProgress(true, 100, "Upload complete");
  markSessionUpload();
  setDatasetReady(true, data.prediction_available !== false);
  showUploadMeta(data);
  setTimeout(() => setUploadProgress(false, 0, ""), 700);
}

function setUploadProgress(visible, pct, label) {
  const wrap = document.getElementById("upload-progress");
  const fill = document.getElementById("progress-fill");
  const text = document.getElementById("progress-label");
  if (!wrap || !fill || !text) return;
  wrap.classList.toggle("visible", !!visible);
  fill.style.width = `${Math.max(0, Math.min(100, pct || 0))}%`;
  text.textContent = label || "Uploading…";
}

function initHomeUpload() {
  const zone = document.getElementById("upload-zone");
  const input = document.getElementById("dataset-file");
  const errorEl = document.getElementById("upload-error");
  if (!zone || !input) return;

  const handleFiles = (files) => {
    const file = files && files[0];
    uploadDatasetFile(file).catch((err) => {
      setUploadProgress(false, 0, "");
      if (errorEl) errorEl.textContent = err.message;
    });
  };

  zone.addEventListener("click", () => input.click());
  zone.addEventListener("keydown", (e) => {
    if (e.key === "Enter" || e.key === " ") {
      e.preventDefault();
      input.click();
    }
  });
  input.addEventListener("change", () => handleFiles(input.files));

  zone.addEventListener("dragover", (e) => {
    e.preventDefault();
    zone.classList.add("dragover");
  });
  zone.addEventListener("dragleave", () => zone.classList.remove("dragover"));
  zone.addEventListener("drop", (e) => {
    e.preventDefault();
    zone.classList.remove("dragover");
    handleFiles(e.dataTransfer.files);
  });

  // Do not unlock nav from a leftover server dataset — wait for upload this session.
  apiGet("/api/dataset/status").catch(() => {});
}

async function initAnalyticsPage() {
  if (!(await requireDatasetOrRedirect())) return;

  const kpis = await apiGet("/api/kpis");
  setKpiValue(document.getElementById("kpi-orders"), kpis.total_orders);
  setKpiValue(document.getElementById("kpi-revenue"), kpis.total_revenue, {
    prefix: "₹",
    digits: 0,
  });
  setKpiValue(document.getElementById("kpi-delivery"), kpis.avg_delivery_time_min, {
    suffix: " min",
    digits: 1,
  });
  setKpiValue(document.getElementById("kpi-delay"), kpis.delay_percentage, {
    suffix: "%",
    digits: 1,
  });

  const options = await apiGet("/api/filters");
  fillSelect(document.getElementById("filter-branch"), options.restaurant_branch);
  fillSelect(document.getElementById("filter-source"), options.order_source);
  fillSelect(document.getElementById("filter-weather"), options.weather);
  fillSelect(document.getElementById("filter-traffic"), options.traffic);

  async function refresh() {
    const filters = {
      restaurant_branch: document.getElementById("filter-branch").value,
      order_source: document.getElementById("filter-source").value,
      weather: document.getElementById("filter-weather").value,
      traffic: document.getElementById("filter-traffic").value,
    };

    const [orderSource, revenue, delays, peak, impact, branch] = await Promise.all([
      apiGet("/api/charts/order-source", filters),
      apiGet("/api/charts/revenue", filters),
      apiGet("/api/charts/delays", filters),
      apiGet("/api/charts/peak-hours", filters),
      apiGet("/api/charts/weather-impact", filters),
      apiGet("/api/charts/branch-comparison", filters),
    ]);

    if (orderSource.available === false) {
      showChartUnavailable("chart-order-source", orderSource.message);
    } else {
      plotPie("chart-order-source", orderSource.labels, orderSource.values, "Order Source Distribution");
    }

    if (revenue.available === false) {
      showChartUnavailable("chart-revenue", revenue.message);
    } else {
      plotLine("chart-revenue", revenue.labels, revenue.values, "Weekly Revenue Trend");
    }

    if (delays.available === false) {
      showChartUnavailable("chart-delays", delays.message);
    } else {
      plotPie("chart-delays", delays.labels, delays.values, "Delayed vs On Time");
    }

    if (peak.available === false) {
      showChartUnavailable("chart-peak", peak.message);
    } else {
      Plotly.newPlot(
        "chart-peak",
        [
          {
            x: peak.labels,
            y: peak.order_counts,
            name: "Orders",
            type: "bar",
            marker: { color: CHART.orders },
          },
          {
            x: peak.labels,
            y: peak.delay_rates,
            name: "Delay %",
            type: "scatter",
            mode: "lines+markers",
            yaxis: "y2",
            line: { color: CHART.delays },
          },
        ],
        {
          ...chartLayoutBase,
          title: { ...chartLayoutBase.title, text: "Peak-Hour Analysis" },
          yaxis: { title: "Orders", gridcolor: "#E6E0D6" },
          yaxis2: { title: "Delay %", overlaying: "y", side: "right" },
          margin: { t: 52, b: 56, l: 48, r: 52 },
        },
        { responsive: true, displayModeBar: false }
      );
    }

    if (impact.available === false) {
      showChartUnavailable("chart-weather-traffic", impact.message);
    } else {
      Plotly.newPlot(
        "chart-weather-traffic",
        [
          {
            x: impact.weather.labels,
            y: impact.weather.avg_delivery_time_min,
            name: "Weather",
            type: "bar",
            marker: { color: CHART.revenue },
          },
          {
            x: impact.traffic.labels,
            y: impact.traffic.avg_delivery_time_min,
            name: "Traffic",
            type: "bar",
            marker: { color: CHART.delays },
            xaxis: "x2",
            yaxis: "y2",
          },
        ],
        {
          ...chartLayoutBase,
          title: { ...chartLayoutBase.title, text: "Traffic & Weather Impact on Delivery Time" },
          grid: { rows: 1, columns: 2, pattern: "independent" },
          showlegend: false,
        },
        { responsive: true, displayModeBar: false }
      );
    }

    if (branch.available === false) {
      showChartUnavailable("chart-branch", branch.message);
    } else {
      Plotly.newPlot(
        "chart-branch",
        [
          {
            x: branch.labels,
            y: branch.orders,
            name: "Orders",
            type: "bar",
            marker: { color: CHART.orders },
          },
          {
            x: branch.labels,
            y: branch.delay_percentage,
            name: "Delay %",
            type: "scatter",
            mode: "lines+markers",
            yaxis: "y2",
            line: { color: CHART.delays },
          },
        ],
        {
          ...chartLayoutBase,
          title: { ...chartLayoutBase.title, text: "Branch Comparison" },
          yaxis: { title: "Orders", gridcolor: "#E6E0D6" },
          yaxis2: { title: "Delay %", overlaying: "y", side: "right" },
          margin: { t: 52, b: 56, l: 48, r: 52 },
        },
        { responsive: true, displayModeBar: false }
      );
    }
  }

  document.getElementById("btn-apply-filters").addEventListener("click", () => {
    refresh().catch((err) => alert(err.message));
  });
  await refresh();
  refreshIcons();
}

async function initPredictPage() {
  if (!(await requireDatasetOrRedirect())) return;

  const availability = await apiGet("/api/predict/availability");
  const banner = document.getElementById("predict-unavailable");
  const workspace = document.getElementById("predict-workspace");
  if (!availability.available) {
    if (banner) {
      banner.classList.remove("d-none");
      const msg = document.getElementById("predict-unavailable-msg");
      if (msg) {
        msg.textContent =
          availability.message ||
          `Missing required features: ${(availability.missing || []).join(", ")}`;
      }
    }
    if (workspace) workspace.classList.add("d-none");
    refreshIcons();
    return;
  }
  if (banner) banner.classList.add("d-none");
  if (workspace) workspace.classList.remove("d-none");

  const options = await apiGet("/api/filters");
  fillSelect(document.getElementById("order_source"), options.order_source, false);
  fillSelect(document.getElementById("restaurant_branch"), options.restaurant_branch, false);
  fillSelect(document.getElementById("weather"), options.weather, false);
  fillSelect(document.getElementById("traffic"), options.traffic, false);
  fillSelect(document.getElementById("peak_hour"), ["Yes", "No"], false);
  fillSelect(document.getElementById("weekend"), ["Yes", "No"], false);

  document.getElementById("predict-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const body = {
      order_source: document.getElementById("order_source").value,
      restaurant_branch: document.getElementById("restaurant_branch").value,
      distance_km: Number(document.getElementById("distance_km").value),
      weather: document.getElementById("weather").value,
      traffic: document.getElementById("traffic").value,
      num_items: Number(document.getElementById("num_items").value),
      prep_time_min: Number(document.getElementById("prep_time_min").value),
      peak_hour: document.getElementById("peak_hour").value,
      weekend: document.getElementById("weekend").value,
      staff_count: Number(document.getElementById("staff_count").value),
    };

    try {
      const result = await apiPost("/api/predict", body);
      const box = document.getElementById("predict-result");
      box.classList.remove("d-none", "delayed", "atrisk");
      if (result.prediction === "Delayed" || result.risk_level === "high") {
        box.classList.add("delayed");
      } else if (result.prediction === "At Risk" || result.risk_level === "medium") {
        box.classList.add("atrisk");
      }

      const delayRiskPct = Math.round((result.delay_probability ?? result.confidence ?? 0) * 100);
      document.getElementById("pred-label").textContent =
        result.display_prediction || result.prediction;
      document.getElementById("pred-confidence").textContent = `${delayRiskPct}%`;
      document.getElementById("confidence-fill").style.width = `${delayRiskPct}%`;

      const factorsEl = document.getElementById("pred-factors");
      factorsEl.innerHTML = "";
      (result.factors || []).forEach((factor) => {
        const li = document.createElement("li");
        li.innerHTML = `<i data-lucide="dot"></i><span>${factor}</span>`;
        factorsEl.appendChild(li);
      });

      document.getElementById("pred-action").textContent =
        result.recommended_action || "Review operational conditions for this order.";
      const placeholder = document.getElementById("predict-placeholder");
      if (placeholder) placeholder.classList.add("d-none");
      refreshIcons();
    } catch (err) {
      alert(err.message);
    }
  });
  refreshIcons();
}

function recommendationTone(rule) {
  if (["traffic_delay", "rain_delivery", "branch_gap"].includes(rule)) return "tone-danger";
  if (["peak_staffing", "weekend_demand", "filter_context"].includes(rule)) return "tone-warn";
  return "tone-ok";
}

function recommendationPriority(rule) {
  if (["traffic_delay", "rain_delivery", "branch_gap"].includes(rule)) {
    return { label: "High", cls: "priority-high" };
  }
  if (["peak_staffing", "weekend_demand", "filter_context"].includes(rule)) {
    return { label: "Medium", cls: "priority-medium" };
  }
  return { label: "Low", cls: "priority-low" };
}

function recommendationLucide(rule) {
  const map = {
    traffic_delay: "car",
    rain_delivery: "cloud-rain",
    peak_staffing: "users",
    branch_gap: "git-branch",
    discount_volume: "percent",
    weekend_demand: "calendar-days",
    cuisine_revenue: "utensils",
    premium_spend: "gem",
    filter_context: "info",
    empty_filter: "circle-alert",
    limited_schema: "info",
  };
  return map[rule] || "lightbulb";
}

async function initRecommendPage() {
  if (!(await requireDatasetOrRedirect())) return;

  const options = await apiGet("/api/filters");
  fillSelect(document.getElementById("rec-branch"), options.restaurant_branch);
  fillSelect(document.getElementById("rec-weekend"), options.weekend);
  fillSelect(document.getElementById("rec-weather"), options.weather);
  fillSelect(document.getElementById("rec-traffic"), options.traffic);
  fillSelect(document.getElementById("rec-source"), options.order_source);

  async function refresh() {
    const filters = {
      restaurant_branch: document.getElementById("rec-branch").value,
      weekend: document.getElementById("rec-weekend").value,
      weather: document.getElementById("rec-weather").value,
      traffic: document.getElementById("rec-traffic").value,
      order_source: document.getElementById("rec-source").value,
    };
    const data = await apiGet("/api/recommend", filters);
    const list = document.getElementById("rec-list");
    list.innerHTML = "";
    data.recommendations.forEach((tip) => {
      const priority = recommendationPriority(tip.rule);
      const card = document.createElement("article");
      card.className = `rec-card ${recommendationTone(tip.rule)}`;
      card.innerHTML = `
        <div class="rec-card-head">
          <div class="icon-badge"><i data-lucide="${recommendationLucide(tip.rule)}"></i></div>
          <span class="priority-badge ${priority.cls}">${priority.label} priority</span>
        </div>
        <h3>${tip.title}</h3>
        <p>${tip.message}</p>
        <div class="rec-stat">${tip.stat}</div>
      `;
      list.appendChild(card);
    });
    refreshIcons();
  }

  document.getElementById("btn-rec-filters").addEventListener("click", () => {
    refresh().catch((err) => alert(err.message));
  });
  await refresh();
}

async function initReportPage() {
  if (!(await requireDatasetOrRedirect())) return;

  const status = await apiGet("/api/dataset/status");
  const label = document.getElementById("report-dataset-label");
  if (label) {
    label.textContent = `Based on active dataset: ${status.filename || "uploaded file"} (${formatNumber(
      status.rows || 0
    )} rows).`;
  }

  const btn = document.getElementById("btn-download-report");
  const errorEl = document.getElementById("report-error");
  const statusEl = document.getElementById("report-status");
  if (!btn) return;

  btn.addEventListener("click", async () => {
    if (errorEl) errorEl.textContent = "";
    if (statusEl) {
      statusEl.classList.remove("d-none");
      statusEl.textContent = "Preparing your report…";
    }
    btn.disabled = true;
    try {
      const res = await fetch("/api/report/pdf");
      if (!res.ok) {
        const err = await res.json().catch(() => ({ detail: res.statusText }));
        throw new Error(typeof err.detail === "string" ? err.detail : "Could not generate report");
      }
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "DeliverWise_Executive_Report.pdf";
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
      if (statusEl) statusEl.textContent = "Report downloaded.";
    } catch (err) {
      if (errorEl) errorEl.textContent = err.message;
      if (statusEl) statusEl.classList.add("d-none");
    } finally {
      btn.disabled = false;
    }
  });
  refreshIcons();
}

document.addEventListener("DOMContentLoaded", async () => {
  await syncDatasetGate();
  refreshIcons();
  const page = document.body.dataset.page;
  if (page === "home") initHomeUpload();
  if (page === "analytics") initAnalyticsPage().catch(console.error);
  if (page === "predict") initPredictPage().catch(console.error);
  if (page === "recommend") initRecommendPage().catch(console.error);
  if (page === "report") initReportPage().catch(console.error);
});
