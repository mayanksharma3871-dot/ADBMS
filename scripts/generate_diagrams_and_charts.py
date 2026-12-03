"""
CartNova: Online Shopping Management System (ADBMS Capstone Project)
File: scripts/generate_diagrams_and_charts.py

Generates publication-grade diagrams and data-driven charts into `diagrams/`:
  1. er_diagram.png            (Entity-Relationship Diagram of all 8 tables + MongoDB link)
  2. relational_schema.png     (Detailed 3NF Relational Schema with FK arrows & types)
  3. system_architecture.png   (Polyglot Persistence 3-Tier Architecture)
  4. monthly_sales_chart.png   (From real MySQL v_monthly_sales_summary export)
  5. mysql_benchmark_chart.png (From real 300k-row MySQL 8.0 benchmark JSON)
  6. mongodb_benchmark_chart.png (From real 50k-doc MongoDB 9.0 benchmark JSON)
"""

import json
import os

PROJ_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIAG_DIR = os.path.join(PROJ_ROOT, "diagrams")
os.environ.setdefault("MPLCONFIGDIR", os.path.join(PROJ_ROOT, ".mplcache"))
os.makedirs(os.environ["MPLCONFIGDIR"], exist_ok=True)
os.makedirs(DIAG_DIR, exist_ok=True)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch


def draw_entity_box(ax, x, y, w, h, title, fields, header_color="#1e3a8a", body_color="#f8fafc"):
    # Body
    body = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                          linewidth=1.6, edgecolor=header_color, facecolor=body_color, zorder=2)
    ax.add_patch(body)
    # Header bar
    hdr_h = 0.42
    hdr = FancyBboxPatch((x, y + h - hdr_h), w, hdr_h, boxstyle="round,pad=0.02,rounding_size=0.10",
                         linewidth=1.4, edgecolor=header_color, facecolor=header_color, zorder=3)
    ax.add_patch(hdr)
    ax.text(x + w / 2, y + h - hdr_h / 2, title, ha="center", va="center",
            color="white", fontsize=10.5, fontweight="bold", zorder=4, family="DejaVu Sans")

    step = (h - hdr_h - 0.14) / max(len(fields), 1)
    for idx, fld in enumerate(fields):
        fy = y + h - hdr_h - 0.14 - idx * step - step * 0.45
        weight = "bold" if fld.startswith("PK ") or fld.startswith("FK ") else "normal"
        col = "#b91c1c" if fld.startswith("PK ") else ("#0369a1" if fld.startswith("FK ") else "#1e293b")
        ax.text(x + 0.14, fy, fld, ha="left", va="center", fontsize=8.3,
                fontweight=weight, color=col, zorder=4, family="DejaVu Sans")


def draw_connector(ax, p1, p2, label="", color="#475569", style="-|>"):
    arr = FancyArrowPatch(p1, p2, arrowstyle=style, mutation_scale=13,
                          linewidth=1.5, color=color, connectionstyle="arc3,rad=0.06", zorder=1)
    ax.add_patch(arr)
    if label:
        mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
        ax.text(mx, my + 0.14, label, ha="center", va="center", fontsize=8.2,
                fontweight="bold", color="#0f172a",
                bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor="#cbd5e1", lw=0.8), zorder=5)


def make_er_diagram():
    fig, ax = plt.subplots(figsize=(16, 10), dpi=220)
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 10)
    ax.axis("off")
    fig.patch.set_facecolor("#ffffff")

    ax.text(8, 9.65, "CartNova — Online Shopping Management System (Entity-Relationship & Polyglot Diagram)",
            ha="center", va="center", fontsize=14.5, fontweight="bold", color="#0f172a")
    ax.text(8, 9.32, "8 Normalized (3NF) MySQL 8.0 Tables + Linked MongoDB `product_specs` Collection",
            ha="center", va="center", fontsize=10, color="#475569")

    # Left column: SUPPLIER, CATEGORY, CUSTOMER
    draw_entity_box(ax, 0.4, 6.4, 3.2, 2.45, "SUPPLIER", [
        "PK supplier_id (INT)",
        "   supplier_name",
        "   contact_person, email (UQ)",
        "   phone, city, country",
        "   rating",
    ], header_color="#1d4ed8")

    draw_entity_box(ax, 0.4, 3.65, 3.2, 2.45, "CATEGORY", [
        "PK category_id (INT)",
        "FK parent_category_id (Self)",
        "   category_name (UQ)",
        "   description",
        "   tax_rate_pct",
    ], header_color="#1d4ed8")

    draw_entity_box(ax, 0.4, 0.4, 3.2, 2.9, "CUSTOMER", [
        "PK customer_id (INT)",
        "   full_name, email (UQ)",
        "   phone, city, state",
        "   shipping_address",
        "   loyalty_tier, reward_points",
        "   registered_at, is_active",
    ], header_color="#7c3aed")

    # Center column: PRODUCT, ORDERS
    draw_entity_box(ax, 4.5, 4.7, 3.5, 3.7, "PRODUCT", [
        "PK product_id (INT)",
        "   sku (UQ)",
        "   product_name",
        "FK category_id",
        "FK supplier_id",
        "   brand, unit_price, cost_price",
        "   discount_pct, mongo_spec_id",
    ], header_color="#0f172a")

    draw_entity_box(ax, 4.5, 0.5, 3.5, 3.2, "ORDERS", [
        "PK order_id (INT)",
        "   order_number (UQ)",
        "FK customer_id",
        "   order_date, order_status",
        "   shipping_city",
        "   subtotal, tax, total_amount",
    ], header_color="#0f172a")

    # Right columns: INVENTORY, MongoDB, ORDER_DETAILS, PAYMENT (zero crossing!)
    draw_entity_box(ax, 9.2, 6.45, 3.2, 2.45, "INVENTORY", [
        "PK inventory_id (INT)",
        "FK product_id (UQ 1:1)",
        "   warehouse_code",
        "   qty_on_hand, qty_reserved",
        "   reorder_level, last_restocked",
    ], header_color="#0d9488")

    draw_entity_box(ax, 12.7, 4.4, 3.0, 3.5, "MongoDB: product_specs", [
        "PK _id ('spec_001'..)",
        "   product_id (1:1 Link)",
        "   specs {flexible schema}",
        "   variants [array]",
        "   highlights [array]",
        "   tags [multikey]",
        "   rating_summary, reviews",
    ], header_color="#15803d", body_color="#f0fdf4")

    draw_entity_box(ax, 9.0, 3.1, 3.2, 2.6, "ORDER_DETAILS", [
        "PK order_detail_id (INT)",
        "FK order_id",
        "FK product_id",
        "   quantity, unit_price",
        "   discount_amount, line_total",
    ], header_color="#b45309")

    draw_entity_box(ax, 9.0, 0.4, 3.2, 2.2, "PAYMENT", [
        "PK payment_id (INT)",
        "FK order_id",
        "   payment_date, method",
        "   status, transaction_ref (UQ)",
        "   amount_paid",
    ], header_color="#be123c")

    # Clean non-overlapping connectors
    draw_connector(ax, (3.6, 7.6), (4.5, 7.3), "1 : N")
    draw_connector(ax, (3.6, 5.0), (4.5, 5.6), "1 : N")
    draw_connector(ax, (8.0, 7.6), (9.2, 7.6), "1 : 1")
    draw_connector(ax, (8.0, 6.0), (12.7, 6.0), "Polyglot 1:1", color="#15803d")
    draw_connector(ax, (8.0, 5.1), (9.0, 4.6), "1 : N")
    draw_connector(ax, (3.6, 1.9), (4.5, 1.9), "1 : N")
    draw_connector(ax, (8.0, 2.8), (9.0, 3.7), "1 : N")
    draw_connector(ax, (8.0, 1.4), (9.0, 1.4), "1 : N")

    plt.tight_layout()
    plt.savefig(os.path.join(DIAG_DIR, "er_diagram.png"), dpi=220, bbox_inches="tight")
    plt.close(fig)


def make_relational_schema():
    fig, ax = plt.subplots(figsize=(16, 9.5), dpi=220)
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 9.5)
    ax.axis("off")
    fig.patch.set_facecolor("#ffffff")

    ax.text(8, 9.15, "Relational Database Schema (MySQL 8.0 InnoDB — 3NF Normalized Tables & Constraints)",
            ha="center", va="center", fontsize=14, fontweight="bold", color="#0f172a")

    tables = [
        (0.4, 6.1, 3.4, 2.6, "SUPPLIER", [
            "PK supplier_id : INT AI",
            "   supplier_name : VARCHAR(120)",
            "   contact_person : VARCHAR(100)",
            "   email : VARCHAR(120) UQ",
            "   city, rating : DEC(3,2) CHK",
        ]),
        (0.4, 3.25, 3.4, 2.6, "CATEGORY", [
            "PK category_id : INT AI",
            "FK parent_category_id : INT NULL",
            "   category_name : VARCHAR(80) UQ",
            "   description : VARCHAR(255)",
            "   tax_rate_pct : DECIMAL(5,2) CHK",
        ]),
        (0.4, 0.35, 3.4, 2.65, "CUSTOMER", [
            "PK customer_id : INT AI",
            "   full_name, email (UQ)",
            "   city, state : VARCHAR(60)",
            "   loyalty_tier : ENUM(4)",
            "   reward_points : INT CHK >= 0",
        ]),
        (4.5, 4.7, 3.8, 3.6, "PRODUCT", [
            "PK product_id : INT AI",
            "   sku : VARCHAR(32) UQ",
            "   product_name : VARCHAR(160)",
            "FK category_id : INT NOT NULL",
            "FK supplier_id : INT NOT NULL",
            "   brand : VARCHAR(80)",
            "   unit_price, cost_price : DEC(10,2)",
            "   mongo_spec_id : VARCHAR(64)",
        ]),
        (4.5, 0.45, 3.8, 3.3, "ORDERS", [
            "PK order_id : INT AI",
            "   order_number : VARCHAR(32) UQ",
            "FK customer_id : INT NOT NULL",
            "   order_date : DATETIME",
            "   order_status : ENUM(5)",
            "   subtotal, tax, shipping",
            "   total_amount : DEC(12,2) CHK",
        ]),
        (9.3, 6.0, 3.4, 2.7, "INVENTORY", [
            "PK inventory_id : INT AI",
            "FK product_id : INT UQ",
            "   warehouse_code : VARCHAR(20)",
            "   qty_on_hand : INT CHK >= 0",
            "   reorder_level : INT CHK >= 0",
        ]),
        (9.3, 3.05, 3.4, 2.7, "ORDER_DETAILS", [
            "PK order_detail_id : INT AI",
            "FK order_id : INT ON DEL CASCADE",
            "FK product_id : INT ON DEL RESTR",
            "   quantity : INT CHK > 0",
            "   unit_price, line_total : DEC",
        ]),
        (9.3, 0.35, 3.4, 2.45, "PAYMENT", [
            "PK payment_id : INT AI",
            "FK order_id : INT ON DEL CASCADE",
            "   payment_date, method : ENUM(6)",
            "   status : ENUM(4), txn_ref UQ",
            "   amount_paid : DEC(12,2)",
        ]),
    ]
    for x, y, w, h, t, flds in tables:
        draw_entity_box(ax, x, y, w, h, t, flds, header_color="#1e293b", body_color="#f8fafc")

    draw_connector(ax, (3.8, 7.3), (4.5, 7.1), "FK")
    draw_connector(ax, (3.8, 4.7), (4.5, 5.4), "FK")
    draw_connector(ax, (3.8, 1.7), (4.5, 1.7), "FK")
    draw_connector(ax, (8.3, 7.2), (9.3, 7.2), "FK (1:1)")
    draw_connector(ax, (8.3, 5.2), (9.3, 4.6), "FK")
    draw_connector(ax, (8.3, 2.8), (9.3, 3.7), "FK")
    draw_connector(ax, (8.3, 1.4), (9.3, 1.4), "FK")

    plt.tight_layout()
    plt.savefig(os.path.join(DIAG_DIR, "relational_schema.png"), dpi=220, bbox_inches="tight")
    plt.close(fig)


def make_architecture_diagram():
    fig, ax = plt.subplots(figsize=(14, 7.5), dpi=220)
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 7.5)
    ax.axis("off")
    fig.patch.set_facecolor("#ffffff")

    ax.text(7, 7.1, "CartNova Polyglot Persistence System Architecture",
            ha="center", va="center", fontsize=14.5, fontweight="bold", color="#0f172a")
    ax.text(7, 6.72, "Separating ACID Transactional Integrity (MySQL 8.0) from Flexible Catalog Attributes (MongoDB 9.0)",
            ha="center", va="center", fontsize=10, color="#475569")

    draw_entity_box(ax, 0.7, 4.3, 12.6, 1.9, "PRESENTATION TIER — Interactive Web Dashboard & Analytics UI", [
        "HTML5 / CSS3 / Canvas Charts (app/static/) — Live Sales Trends, Product Catalog Search, MongoDB Spec Inspector, Order Checkout & Benchmarks"
    ], header_color="#2563eb", body_color="#eff6ff")

    draw_entity_box(ax, 2.2, 2.3, 9.6, 1.45, "APPLICATION & API TIER — Python 3.14 + Flask REST Backend (app/server.py)", [
        "Endpoints: /api/overview | /api/products (MySQL + MongoDB Join) | /api/orders/place (ACID SP) | /api/benchmarks",
        "Drivers: PyMySQL (127.0.0.1:3308) + PyMongo (127.0.0.1:27018)"
    ], header_color="#0f172a", body_color="#f8fafc")

    draw_entity_box(ax, 0.7, 0.3, 6.0, 1.6, "MYSQL 8.0.46 (InnoDB) — Relational Core (:3308)", [
        "8 Normalized Tables (CUSTOMER, PRODUCT, ORDERS, PAYMENT, INVENTORY...)",
        "ACID Transactions (sp_place_order + FOR UPDATE), Triggers & Monthly Sales Views",
        "B-Tree Composite & FULLTEXT Indexes"
    ], header_color="#0369a1", body_color="#f0f9ff")

    draw_entity_box(ax, 7.3, 0.3, 6.0, 1.6, "MONGODB 9.0.8 (WiredTiger) — Document Store (:27018)", [
        "Collection: online_shopping_db.product_specs (Heterogeneous Category Specs)",
        "Embedded Variants, Highlights, Feature Tags & Verified Buyer Reviews",
        "Compound, Multikey, Sparse Nested & Weighted Text Indexes"
    ], header_color="#15803d", body_color="#f0fdf4")

    draw_connector(ax, (7.0, 4.3), (7.0, 3.78), "HTTP/JSON REST", color="#2563eb")
    draw_connector(ax, (4.8, 2.3), (3.7, 1.93), "SQL / ACID", color="#0369a1")
    draw_connector(ax, (9.2, 2.3), (10.3, 1.93), "BSON / Aggregation", color="#15803d")

    plt.tight_layout()
    plt.savefig(os.path.join(DIAG_DIR, "system_architecture.png"), dpi=220, bbox_inches="tight")
    plt.close(fig)


def make_data_charts():
    # 1. Monthly sales chart
    sales_path = os.path.join(DIAG_DIR, "sales_summary_export.json")
    if os.path.exists(sales_path):
        with open(sales_path, "r", encoding="utf-8") as f:
            sdata = json.load(f)
        monthly = sdata["monthly_sales"]
        cats = sdata["category_sales"]

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.4), dpi=220)
        months = [m["sales_month"][2:] for m in monthly]
        revs = [m["net_revenue"] / 1000.0 for m in monthly]
        bars = ax1.bar(months, revs, color="#2563eb", edgecolor="#1e40af", width=0.6)
        ax1.set_title("Monthly Net Sales Revenue (Jan–Nov 2026)", fontsize=12, fontweight="bold")
        ax1.set_ylabel("Revenue (INR Thousands)")
        ax1.set_xlabel("Month (YY-MM)")
        ax1.grid(axis="y", linestyle="--", alpha=0.4)
        for b in bars:
            ax1.text(b.get_x() + b.get_width() / 2, b.get_height() + 2,
                     f"{b.get_height():.0f}k", ha="center", va="bottom", fontsize=8)

        cat_names = [c["category_name"] for c in cats]
        cat_vals = [c["net_sales"] / 1000.0 for c in cats]
        ax2.barh(cat_names[::-1], cat_vals[::-1], color="#0d9488", edgecolor="#0f766e")
        ax2.set_title("Category-Wise Net Sales Contribution", fontsize=12, fontweight="bold")
        ax2.set_xlabel("Net Sales (INR Thousands)")
        ax2.grid(axis="x", linestyle="--", alpha=0.4)
        for idx, val in enumerate(cat_vals[::-1]):
            ax2.text(val + 3, idx, f"₹{val:.1f}k", va="center", fontsize=8.5, fontweight="bold")

        plt.tight_layout()
        plt.savefig(os.path.join(DIAG_DIR, "monthly_sales_chart.png"), dpi=220, bbox_inches="tight")
        plt.close(fig)

    # 2. MySQL benchmark chart
    mysql_path = os.path.join(DIAG_DIR, "mysql_benchmark_results.json")
    if os.path.exists(mysql_path):
        with open(mysql_path, "r", encoding="utf-8") as f:
            mdata = json.load(f)
        rows = mdata["benchmarks"]
        labels = [f"{r['id']}\n({r['speedup_x']}x)" for r in rows]
        bef = [r["before_ms"] for r in rows]
        aft = [r["after_ms"] for r in rows]

        x = range(len(rows))
        w = 0.36
        fig, ax = plt.subplots(figsize=(11, 5.2), dpi=220)
        b1 = ax.bar([i - w / 2 for i in x], bef, width=w, label="Before Secondary Index", color="#ef4444")
        b2 = ax.bar([i + w / 2 for i in x], aft, width=w, label="After Composite / FULLTEXT Index", color="#2563eb")
        ax.set_xticks(list(x))
        ax.set_xticklabels(labels, fontsize=9.5, fontweight="bold")
        ax.set_ylabel("Query Latency (ms) — Log Scale")
        ax.set_yscale("log")
        ax.set_title(f"MySQL 8.0 Query Performance Before vs. After Indexing ({mdata['total_rows']:,} Total Rows)",
                     fontsize=12.5, fontweight="bold")
        ax.legend()
        ax.grid(axis="y", linestyle="--", alpha=0.4)
        for bar in b1:
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() * 1.12,
                    f"{bar.get_height():.1f}ms", ha="center", va="bottom", fontsize=8, color="#991b1b", fontweight="bold")
        for bar in b2:
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() * 1.12,
                    f"{bar.get_height():.2f}ms", ha="center", va="bottom", fontsize=8, color="#1e3a8a", fontweight="bold")
        plt.tight_layout()
        plt.savefig(os.path.join(DIAG_DIR, "mysql_benchmark_chart.png"), dpi=220, bbox_inches="tight")
        plt.close(fig)

    # 3. MongoDB benchmark chart
    mongo_path = os.path.join(DIAG_DIR, "mongo_benchmark_results.json")
    if os.path.exists(mongo_path):
        with open(mongo_path, "r", encoding="utf-8") as f:
            mg = json.load(f)
        rows = mg["benchmarks"]
        labels = [f"{r['id']}\n({r['speedup_x']}x)" for r in rows]
        bef = [r["before_ms"] for r in rows]
        aft = [r["after_ms"] for r in rows]

        x = range(len(rows))
        w = 0.36
        fig, ax = plt.subplots(figsize=(10.5, 5.2), dpi=220)
        b1 = ax.bar([i - w / 2 for i in x], bef, width=w, label="Before Index (COLLSCAN)", color="#f97316")
        b2 = ax.bar([i + w / 2 for i in x], aft, width=w, label="After Index (IXSCAN / TEXT)", color="#16a34a")
        ax.set_xticks(list(x))
        ax.set_xticklabels(labels, fontsize=9.5, fontweight="bold")
        ax.set_ylabel("Query Latency (ms)")
        ax.set_title(f"MongoDB 9.0 Query Performance Before vs. After Indexing ({mg['total_docs']:,} Documents)",
                     fontsize=12.5, fontweight="bold")
        ax.legend()
        ax.grid(axis="y", linestyle="--", alpha=0.4)
        for bar in b1:
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.8,
                    f"{bar.get_height():.1f}ms", ha="center", va="bottom", fontsize=8.5, color="#9a3412", fontweight="bold")
        for bar in b2:
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.8,
                    f"{bar.get_height():.2f}ms", ha="center", va="bottom", fontsize=8.5, color="#166534", fontweight="bold")
        plt.tight_layout()
        plt.savefig(os.path.join(DIAG_DIR, "mongodb_benchmark_chart.png"), dpi=220, bbox_inches="tight")
        plt.close(fig)


def main():
    make_er_diagram()
    make_relational_schema()
    make_architecture_diagram()
    make_data_charts()
    print("Generated all diagrams and charts in:", DIAG_DIR)


if __name__ == "__main__":
    main()
