const fmtINR = (v) => "₹" + Number(v || 0).toLocaleString("en-IN", { maximumFractionDigits: 2 });

const tabTitles = {
  overview: "Sales Overview & Monthly Reports",
  catalog: "Product Catalog & MongoDB Specifications",
  orders: "Order Transactions, ACID Stock Control & Alerts",
  benchmarks: "MySQL 8.0 & MongoDB 9.0 Indexing Benchmarks",
};

document.querySelectorAll(".nav-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".nav-btn").forEach((b) => b.classList.remove("active"));
    document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
    btn.classList.add("active");
    const tab = btn.dataset.tab;
    document.getElementById(`tab-${tab}`).classList.add("active");
    document.getElementById("page-title").textContent = tabTitles[tab];
  });
});

function drawBarLineMonthly(canvasId, items) {
  const canvas = document.getElementById(canvasId);
  if (!canvas || !items.length) return;
  const ctx = canvas.getContext("2d");
  const W = canvas.width, H = canvas.height;
  ctx.clearRect(0, 0, W, H);
  const pad = { top: 24, right: 20, bottom: 44, left: 68 };
  const plotW = W - pad.left - pad.right;
  const plotH = H - pad.top - pad.bottom;
  const maxVal = Math.max(...items.map((x) => Number(x.net_revenue))) * 1.12;

  ctx.strokeStyle = "#e2e8f0";
  ctx.fillStyle = "#64748b";
  ctx.font = "11px Segoe UI";
  for (let i = 0; i <= 4; i++) {
    const y = pad.top + (plotH * i) / 4;
    ctx.beginPath(); ctx.moveTo(pad.left, y); ctx.lineTo(W - pad.right, y); ctx.stroke();
    const labelVal = Math.round(maxVal * (1 - i / 4));
    ctx.fillText("₹" + (labelVal / 1000).toFixed(0) + "k", 10, y + 4);
  }

  const step = plotW / items.length;
  const barW = Math.min(34, step * 0.56);
  items.forEach((d, i) => {
    const val = Number(d.net_revenue);
    const barH = (val / maxVal) * plotH;
    const x = pad.left + i * step + (step - barW) / 2;
    const y = pad.top + plotH - barH;
    const grad = ctx.createLinearGradient(0, y, 0, pad.top + plotH);
    grad.addColorStop(0, "#2563eb");
    grad.addColorStop(1, "#60a5fa");
    ctx.fillStyle = grad;
    ctx.fillRect(x, y, barW, barH);

    ctx.fillStyle = "#334155";
    ctx.font = "10px Segoe UI";
    ctx.fillText(d.sales_month.slice(2), x + 2, H - 18);
  });
}

function drawHorizontalBars(canvasId, items, labelKey, valKey, color = "#0d9488") {
  const canvas = document.getElementById(canvasId);
  if (!canvas || !items.length) return;
  const ctx = canvas.getContext("2d");
  const W = canvas.width, H = canvas.height;
  ctx.clearRect(0, 0, W, H);
  const top = items.slice(0, 7);
  const maxVal = Math.max(...top.map((x) => Number(x[valKey]))) * 1.15;
  const padL = 155, padR = 75, padT = 16, rowH = (H - 30) / top.length;

  top.forEach((item, i) => {
    const y = padT + i * rowH;
    const val = Number(item[valKey]);
    const w = ((W - padL - padR) * val) / maxVal;
    ctx.fillStyle = "#334155";
    ctx.font = "12px Segoe UI";
    ctx.fillText(String(item[labelKey]).slice(0, 20), 8, y + rowH * 0.55);

    ctx.fillStyle = color;
    ctx.fillRect(padL, y + 6, Math.max(4, w), rowH - 14);

    ctx.fillStyle = "#0f172a";
    ctx.font = "bold 11px Segoe UI";
    ctx.fillText("₹" + (val / 1000).toFixed(1) + "k", padL + w + 8, y + rowH * 0.55);
  });
}

function drawBenchmarkPairChart(canvasId, rows, labelColorAfter = "#16a34a") {
  const canvas = document.getElementById(canvasId);
  if (!canvas || !rows || !rows.length) return;
  const ctx = canvas.getContext("2d");
  const W = canvas.width, H = canvas.height;
  ctx.clearRect(0, 0, W, H);

  const pad = { top: 32, right: 20, bottom: 44, left: 56 };
  const plotW = W - pad.left - pad.right;
  const plotH = H - pad.top - pad.bottom;
  const maxVal = Math.max(...rows.map((r) => Math.max(r.before_ms, r.after_ms))) * 1.15;

  // Legend
  ctx.fillStyle = "#ef4444"; ctx.fillRect(pad.left, 8, 12, 12);
  ctx.fillStyle = "#334155"; ctx.font = "12px Segoe UI"; ctx.fillText("Before Index (ms)", pad.left + 18, 18);
  ctx.fillStyle = labelColorAfter; ctx.fillRect(pad.left + 150, 8, 12, 12);
  ctx.fillStyle = "#334155"; ctx.fillText("After Index (ms)", pad.left + 168, 18);

  const groupW = plotW / rows.length;
  const barW = Math.min(28, groupW * 0.32);

  rows.forEach((r, i) => {
    const gx = pad.left + i * groupW + groupW * 0.18;
    const h1 = (r.before_ms / maxVal) * plotH;
    const h2 = Math.max(3, (r.after_ms / maxVal) * plotH);

    ctx.fillStyle = "#ef4444";
    ctx.fillRect(gx, pad.top + plotH - h1, barW, h1);
    ctx.fillStyle = "#991b1b"; ctx.font = "bold 10px Segoe UI";
    ctx.fillText(r.before_ms.toFixed(1), gx, pad.top + plotH - h1 - 4);

    ctx.fillStyle = labelColorAfter;
    ctx.fillRect(gx + barW + 6, pad.top + plotH - h2, barW, h2);
    ctx.fillStyle = "#0f172a";
    ctx.fillText(r.after_ms.toFixed(2), gx + barW + 6, pad.top + plotH - h2 - 4);

    ctx.fillStyle = "#334155"; ctx.font = "bold 12px Segoe UI";
    ctx.fillText(`${r.id} (${r.speedup_x}x)`, gx, H - 16);
  });
}

async function loadOverview() {
  const res = await fetch("/api/overview");
  const data = await res.json();
  const k = data.kpis;
  const cards = [
    { label: "Total Net Revenue", val: fmtINR(k.total_revenue), sub: `${k.total_orders} orders placed` },
    { label: "Average Order Value", val: fmtINR(k.avg_order_value), sub: "Excl. cancelled orders" },
    { label: "Active Catalog SKUs", val: k.total_products, sub: `${k.mongo_specs_count} MongoDB spec docs` },
    { label: "Registered Customers", val: k.total_customers, sub: "Loyalty tiers enabled" },
    { label: "Low Stock Alerts", val: k.low_stock_count, sub: "Items at/below reorder level" },
  ];
  document.getElementById("kpi-grid").innerHTML = cards
    .map((c) => `<div class="kpi-card"><div class="kpi-label">${c.label}</div><div class="kpi-val">${c.val}</div><div class="kpi-sub">${c.sub}</div></div>`)
    .join("");

  drawBarLineMonthly("monthlyChart", data.monthly_sales);
  drawHorizontalBars("categoryChart", data.category_sales, "category_name", "net_sales", "#0d9488");

  document.querySelector("#monthly-table tbody").innerHTML = data.monthly_sales
    .map((m) => `<tr><td><b>${m.sales_month}</b></td><td>${m.total_orders}</td><td>${m.total_units_sold}</td><td>${fmtINR(m.gross_subtotal)}</td><td>${fmtINR(m.total_tax)}</td><td><b>${fmtINR(m.net_revenue)}</b></td><td>${fmtINR(m.avg_order_value)}</td></tr>`)
    .join("");

  document.querySelector("#payment-table tbody").innerHTML = data.payment_mix
    .map((p) => `<tr><td><b>${p.payment_method}</b></td><td>${p.txn_count}</td><td>${fmtINR(p.total_amount)}</td></tr>`)
    .join("");
}

let allProducts = [];
function renderSpecInspector(p) {
  const doc = p.mongo_doc || {};
  const specs = doc.specs || {};
  const rating = doc.rating_summary || {};
  const specEntries = Object.entries(specs)
    .map(([k, v]) => `<div class="spec-box"><div class="k">${k}</div><div class="v">${typeof v === "object" ? JSON.stringify(v) : v}</div></div>`)
    .join("");
  const tags = (doc.tags || []).map((t) => `<span class="chip">#${t}</span>`).join("");

  document.getElementById("spec-detail").innerHTML = `
    <h4>${p.product_name}</h4>
    <p class="muted">${p.sku} · ${p.brand} · MongoDB _id: <b>${p.mongo_spec_id}</b> · Rating: <b>${rating.avg_rating ?? "N/A"}★</b> (${rating.total_reviews ?? 0} reviews)</p>
    <div class="chip-row">${tags}</div>
    <div class="spec-kv">${specEntries}</div>
    <pre class="json-box">${JSON.stringify(doc, null, 2)}</pre>
  `;
}

async function loadCatalog() {
  const q = document.getElementById("search-input").value;
  const cat = document.getElementById("category-filter").value;
  const res = await fetch(`/api/products?q=${encodeURIComponent(q)}&category=${encodeURIComponent(cat)}`);
  const data = await res.json();
  allProducts = data.products;

  const sel = document.getElementById("category-filter");
  if (sel.options.length <= 1) {
    data.categories.forEach((c) => {
      const opt = document.createElement("option");
      opt.value = c; opt.textContent = c;
      sel.appendChild(opt);
    });
  }

  document.getElementById("catalog-count").textContent = `${allProducts.length} items`;
  const tbody = document.querySelector("#catalog-table tbody");
  tbody.innerHTML = allProducts
    .map((p, idx) => `
      <tr data-idx="${idx}" style="cursor:pointer;">
        <td><code>${p.sku}</code></td>
        <td><b>${p.product_name}</b></td>
        <td>${p.category_name}</td>
        <td>${fmtINR(p.effective_price)}</td>
        <td>${p.qty_on_hand}</td>
        <td><span class="status-pill status-${p.stock_status}">${p.stock_status}</span></td>
      </tr>
    `).join("");

  tbody.querySelectorAll("tr").forEach((tr) => {
    tr.addEventListener("click", () => {
      tbody.querySelectorAll("tr").forEach((r) => r.classList.remove("selected"));
      tr.classList.add("selected");
      renderSpecInspector(allProducts[Number(tr.dataset.idx)]);
    });
  });

  if (allProducts.length) {
    tbody.querySelector("tr").classList.add("selected");
    renderSpecInspector(allProducts[0]);
  }
}

async function loadOrders() {
  const res = await fetch("/api/orders");
  const data = await res.json();

  document.querySelector("#lowstock-table tbody").innerHTML = data.low_stock
    .map((s) => `<tr><td><code>${s.sku}</code></td><td>${s.product_name}</td><td>${s.warehouse_code}</td><td><b>${s.qty_on_hand}</b></td><td>${s.reorder_level}</td><td>+${s.suggested_reorder_qty}</td></tr>`)
    .join("");

  document.querySelector("#orders-table tbody").innerHTML = data.orders
    .map((o) => `<tr><td><code>${o.order_number}</code></td><td>${o.customer_name}</td><td><span class="status-pill status-${o.order_status}">${o.order_status}</span></td><td>${o.payment_method || "-"}</td><td><b>${fmtINR(o.total_amount)}</b></td></tr>`)
    .join("");

  document.querySelector("#customers-table tbody").innerHTML = data.top_customers
    .map((c) => `<tr><td><b>${c.full_name}</b></td><td>${c.city}</td><td>${c.loyalty_tier}</td><td>${c.completed_orders}</td><td><b>${fmtINR(c.total_spent)}</b></td></tr>`)
    .join("");

  const custSel = document.getElementById("ord-customer");
  if (!custSel.options.length) {
    custSel.innerHTML = data.customers.map((c) => `<option value="${c.customer_id}">${c.full_name} (${c.city})</option>`).join("");
  }
  const prodSel = document.getElementById("ord-product");
  prodSel.innerHTML = data.product_choices.map((p) => `<option value="${p.product_id}">${p.product_name} — ${fmtINR(p.effective_price)} (Stock: ${p.qty_on_hand})</option>`).join("");
}

async function loadBenchmarks() {
  const res = await fetch("/api/benchmarks");
  const data = await res.json();
  const mysqlRows = data.mysql?.benchmarks || [];
  const mongoRows = data.mongodb?.benchmarks || [];

  drawBenchmarkPairChart("mysqlBenchChart", mysqlRows, "#2563eb");
  drawBenchmarkPairChart("mongoBenchChart", mongoRows, "#16a34a");

  const combined = [
    ...mysqlRows.map((r) => ({
      engine: "MySQL 8.0",
      id: r.id,
      title: r.title,
      before: r.before_ms,
      after: r.after_ms,
      speedup: r.speedup_x,
      detail: `${r.latency_reduction_pct}% latency cut`,
    })),
    ...mongoRows.map((r) => ({
      engine: "MongoDB 9.0",
      id: r.id,
      title: r.title,
      before: r.before_ms,
      after: r.after_ms,
      speedup: r.speedup_x,
      detail: `${r.before_docs_examined.toLocaleString()} -> ${r.after_docs_examined.toLocaleString()} docs (${r.after_plan})`,
    })),
  ];

  document.querySelector("#benchmark-table tbody").innerHTML = combined
    .map((b) => `<tr><td><b>${b.engine}</b></td><td><code>${b.id}</code></td><td>${b.title}</td><td>${b.before.toFixed(2)}</td><td><b>${b.after.toFixed(2)}</b></td><td><span class="status-pill status-Success">${b.speedup}x faster</span></td><td>${b.detail}</td></tr>`)
    .join("");
}

document.getElementById("search-btn").addEventListener("click", loadCatalog);
document.getElementById("category-filter").addEventListener("change", loadCatalog);
document.getElementById("order-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const fb = document.getElementById("order-feedback");
  fb.className = "feedback";
  fb.textContent = "Executing ACID transaction...";
  const resp = await fetch("/api/orders/place", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      customer_id: document.getElementById("ord-customer").value,
      product_id: document.getElementById("ord-product").value,
      quantity: document.getElementById("ord-qty").value,
      payment_method: document.getElementById("ord-method").value,
    }),
  });
  const body = await resp.json();
  fb.className = "feedback " + (resp.ok ? "ok" : "err");
  fb.textContent = body.message;
  if (resp.ok) {
    loadOrders();
    loadOverview();
    loadCatalog();
  }
});

const urlParams = new URLSearchParams(window.location.search);
const initialTab = urlParams.get("tab");
if (initialTab && tabTitles[initialTab]) {
  document.querySelectorAll(".nav-btn").forEach((b) => b.classList.toggle("active", b.dataset.tab === initialTab));
  document.querySelectorAll(".tab-panel").forEach((p) => p.classList.toggle("active", p.id === `tab-${initialTab}`));
  document.getElementById("page-title").textContent = tabTitles[initialTab];
}

Promise.all([loadOverview(), loadCatalog(), loadOrders(), loadBenchmarks()]).then(() => {
  document.body.dataset.ready = "true";
});
