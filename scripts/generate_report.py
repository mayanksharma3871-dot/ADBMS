"""
CartNova: Online Shopping Management System (ADBMS Capstone Project)
File: scripts/generate_report.py

Builds both:
  - Name_RollNo/Name_RollNo_Report.docx  (Formatted Microsoft Word Report)
  - Name_RollNo/Name_RollNo_Report.pdf   (Formatted PDF Report via ReportLab)
Also copies root deliverables `Name_RollNo.docx` and `Name_RollNo.pdf`
so any Drive upload convention works out of the box.
"""

import json
import os
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image as RLImage,
    Table as RLTable, TableStyle, PageBreak, Preformatted
)

PROJ_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIAG_DIR = os.path.join(PROJ_ROOT, "diagrams")
SHOT_DIR = os.path.join(PROJ_ROOT, "screenshots")
SUB_DIR = os.path.join(PROJ_ROOT, "Name_RollNo")


def load_json(path, default=None):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return default if default is not None else {}


def load_text(path, max_chars=2800):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            txt = f.read()
        return txt[:max_chars] + ("\n... [truncated]" if len(txt) > max_chars else "")
    return ""


def set_cell_bg(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def add_docx_table(doc, headers, rows, col_widths=None):
    tbl = doc.add_table(rows=1, cols=len(headers))
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr_cells = tbl.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = str(h)
        set_cell_bg(hdr_cells[i], "1E3A8A")
        for p in hdr_cells[i].paragraphs:
            for r in p.runs:
                r.bold = True
                r.font.size = Pt(9.5)
                r.font.color.rgb = RGBColor(255, 255, 255)
    for r_idx, row in enumerate(rows):
        cells = tbl.add_row().cells
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for i, val in enumerate(row):
            cells[i].text = str(val)
            set_cell_bg(cells[i], bg)
            for p in cells[i].paragraphs:
                for run in p.runs:
                    run.font.size = Pt(9)
    if col_widths:
        for row in tbl.rows:
            for idx, w in enumerate(col_widths):
                row.cells[idx].width = Inches(w)
    doc.add_paragraph()


def add_docx_code(doc, code_str):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.15)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(code_str)
    run.font.name = "Consolas"
    run.font.size = Pt(8)
    run.font.color.rgb = RGBColor(30, 41, 59)


def build_docx(out_path, mysql_bench, mongo_bench, sales_data, mysql_log, mongo_log):
    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Inches(0.75)
        sec.bottom_margin = Inches(0.75)
        sec.left_margin = Inches(0.8)
        sec.right_margin = Inches(0.8)

    # Cover Page
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Inches(1.2)
    r = p.add_run("ADVANCED DATABASE MANAGEMENT SYSTEMS (ADBMS)\nCAPSTONE PROJECT REPORT")
    r.bold = True
    r.font.size = Pt(14)
    r.font.color.rgb = RGBColor(37, 99, 235)

    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_before = Inches(0.35)
    r2 = p2.add_run("CartNova: Online Shopping Management System")
    r2.bold = True
    r2.font.size = Pt(24)
    r2.font.color.rgb = RGBColor(15, 23, 42)

    p3 = doc.add_paragraph()
    p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r3 = p3.add_run("Hybrid Polyglot Persistence Architecture Using MySQL 8.0 (InnoDB) & MongoDB 9.0 (WiredTiger)")
    r3.italic = True
    r3.font.size = Pt(12)
    r3.font.color.rgb = RGBColor(71, 85, 105)

    doc.add_paragraph("\n")
    add_docx_table(
        doc,
        ["Submission Field", "Details"],
        [
            ["Project Topic", "1. Online Shopping Management System"],
            ["Student Name", "[Enter Your Full Name]"],
            ["Roll Number", "[Enter Your Roll No]"],
            ["Primary Relational DB", "MySQL 8.0.46 (InnoDB Engine, Port 3308)"],
            ["NoSQL Document Store", "MongoDB 9.0.8 (WiredTiger Engine, Port 27018)"],
            ["Application Stack", "Python 3.14, Flask 3.1, PyMySQL, PyMongo, HTML5 Canvas"],
            ["Submission Date", "November 30, 2026"],
        ],
        col_widths=[2.4, 4.3],
    )
    doc.add_page_break()

    # Chapter 1
    doc.add_heading("1. Problem Statement & Project Objectives", level=1)
    doc.add_paragraph(
        "Modern e-commerce platforms must reconcile two conflicting data management requirements: "
        "(1) strict ACID transactional guarantees for customer orders, inventory deduction, and payment settlement, "
        "and (2) flexible, schema-evolutionary storage for heterogeneous product specifications across diverse categories "
        "such as laptops, audio gear, apparel, kitchen appliances, and technical books. "
        "CartNova solves this via a Polyglot Persistence architecture combining MySQL 8.0 and MongoDB 9.0."
    )
    doc.add_heading("1.1 Main System Modules", level=2)
    add_docx_table(
        doc,
        ["Module", "Key Capabilities", "Backing Store"],
        [
            ["Customer Management", "Registration, loyalty tiers (Bronze–Platinum), reward points, CLV tracking", "MySQL (CUSTOMER)"],
            ["Product & Category", "Hierarchical self-referencing categories, SKU catalog, category-specific technical specs", "MySQL + MongoDB"],
            ["Order & Payment", "ACID order placement (sp_place_order), row locking (FOR UPDATE), payment & refund status", "MySQL (ORDERS, ORDER_DETAILS, PAYMENT)"],
            ["Stock & Supplier", "Warehouse inventory tracking, automated stock deduction/restock triggers, reorder alerts", "MySQL (INVENTORY, SUPPLIER)"],
            ["Sales Reports & Search", "Monthly sales growth (LAG window), category share, indexed full-text & attribute search", "MySQL Views + MongoDB Pipelines"],
        ],
        col_widths=[1.7, 3.4, 1.6],
    )

    # Chapter 2
    doc.add_heading("2. System Architecture & Database Design", level=1)
    doc.add_paragraph(
        "The application separates transactional state from variable specification attributes. "
        "MySQL maintains 8 Third-Normal-Form (3NF) tables linked by foreign keys and CHECK constraints, "
        "while MongoDB stores rich product specification documents linked 1-to-1 via `product_id` and `mongo_spec_id`."
    )
    for img_name, caption in [
        ("system_architecture.png", "Figure 2.1: CartNova 3-Tier Polyglot Persistence Architecture"),
        ("er_diagram.png", "Figure 2.2: Entity-Relationship Diagram (8 Relational Tables + MongoDB Link)"),
        ("relational_schema.png", "Figure 2.3: 3NF Relational Schema with Data Types and Foreign Keys"),
    ]:
        p_img = os.path.join(DIAG_DIR, img_name)
        if os.path.exists(p_img):
            doc.add_picture(p_img, width=Inches(6.6))
            cap = doc.add_paragraph(caption)
            cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            cap.runs[0].italic = True
            cap.runs[0].font.size = Pt(9)

    doc.add_heading("2.1 Normalization & Data Dictionary (3NF Verification)", level=2)
    doc.add_paragraph(
        "• 1NF: All relational columns store atomic scalar values; multi-valued arrays (variants, tags, sizes, ports) reside in MongoDB.\n"
        "• 2NF: Non-key attributes in ORDER_DETAILS (quantity, unit_price, line_total) depend fully on the order-product pair.\n"
        "• 3NF: Tax slabs live in CATEGORY, supplier metadata in SUPPLIER, and stock levels in INVENTORY—eliminating transitive dependencies."
    )
    add_docx_table(
        doc,
        ["Table Name", "Primary Key", "Foreign Keys & Key Constraints"],
        [
            ["CATEGORY", "category_id", "Self-FK parent_category_id -> CATEGORY; UNIQUE category_name; CHECK tax_rate_pct <= 28"],
            ["SUPPLIER", "supplier_id", "UNIQUE email; CHECK rating BETWEEN 1.00 AND 5.00"],
            ["CUSTOMER", "customer_id", "UNIQUE email; ENUM loyalty_tier; CHECK reward_points >= 0"],
            ["PRODUCT", "product_id", "FK category_id, supplier_id; UNIQUE sku; mongo_spec_id link; CHECK prices > 0"],
            ["INVENTORY", "inventory_id", "UNIQUE FK product_id (1:1); CHECK qty_on_hand >= 0, reorder_level >= 0"],
            ["ORDERS", "order_id", "FK customer_id; UNIQUE order_number; ENUM order_status; CHECK totals >= 0"],
            ["ORDER_DETAILS", "order_detail_id", "FK order_id (CASCADE), product_id (RESTRICT); UNIQUE(order_id, product_id)"],
            ["PAYMENT", "payment_id", "FK order_id (CASCADE); ENUM payment_method & payment_status; UNIQUE transaction_ref"],
        ],
        col_widths=[1.4, 1.3, 4.0],
    )

    # Chapter 3
    doc.add_page_break()
    doc.add_heading("3. SQL Implementation, ACID Transactions & Monthly Reports", level=1)
    doc.add_paragraph(
        "The MySQL 8.0 implementation enforces business integrity inside the database engine using "
        "3 triggers (trg_before_order_detail_insert, trg_after_order_detail_insert, trg_after_order_cancel_restore), "
        "4 reporting views, and the ACID stored procedure sp_place_order."
    )

    monthly = sales_data.get("monthly_sales", [])
    if monthly:
        doc.add_heading("3.1 Monthly Sales Report (Jan–Nov 2026)", level=2)
        m_rows = [
            [
                m["sales_month"], m["total_orders"], m["total_units_sold"],
                f"INR {m['gross_subtotal']:,.2f}", f"INR {m['total_tax']:,.2f}",
                f"INR {m['net_revenue']:,.2f}", f"INR {m['avg_order_value']:,.2f}"
            ]
            for m in monthly
        ]
        add_docx_table(
            doc,
            ["Month", "Orders", "Units", "Gross Subtotal", "Tax", "Net Revenue", "Avg Order"],
            m_rows,
        )

    sales_chart = os.path.join(DIAG_DIR, "monthly_sales_chart.png")
    if os.path.exists(sales_chart):
        doc.add_picture(sales_chart, width=Inches(6.6))
        cap = doc.add_paragraph("Figure 3.1: Monthly Sales Revenue & Category Revenue Share")
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.runs[0].italic = True
        cap.runs[0].font.size = Pt(9)

    doc.add_heading("3.2 Captured MySQL 8.0 Execution Output", level=2)
    add_docx_code(doc, mysql_log[:2200])

    # Chapter 4
    doc.add_page_break()
    doc.add_heading("4. MongoDB Implementation (Product Specifications)", level=1)
    doc.add_paragraph(
        "MongoDB 9.0 stores 30 heterogeneous product documents in `online_shopping_db.product_specs`. "
        "Unlike rigid relational EAV tables, each category carries native nested attributes—for example, "
        "`specs.processor`, `specs.ram_gb`, `specs.display` for laptops versus `specs.fabric`, `specs.available_sizes` for apparel, "
        "and `specs.pump_pressure_bar`, `specs.energy_rating_stars` for kitchen appliances—alongside embedded variants, tags, and verified reviews."
    )
    doc.add_heading("4.1 Aggregation & Query Demonstrations", level=2)
    doc.add_paragraph(
        "• Nested subdocument filtering (`specs.ram_gb >= 16` in Laptops & Tablets)\n"
        "• Multikey array filtering (`tags: 'wireless'` with `rating_summary.avg_rating >= 4.7`)\n"
        "• Aggregation pipelines (`$group` category rating stats, `$unwind` top feature tags)\n"
        "• Atomic review updates (`$push` to `recent_reviews` + `$inc` on review counters)"
    )
    add_docx_code(doc, mongo_log[:2200])

    # Chapter 5
    doc.add_page_break()
    doc.add_heading("5. Indexing & Query Performance Comparison", level=1)
    doc.add_paragraph(
        f"To evaluate indexing impact at scale, we seeded an isolated MySQL benchmark database (`online_shopping_bench`) with "
        f"{mysql_bench.get('total_rows', 0):,} rows across all 8 tables and a MongoDB benchmark collection (`product_specs_bench`) "
        f"with {mongo_bench.get('total_docs', 0):,} heterogeneous product documents."
    )

    doc.add_heading("5.1 MySQL 8.0 Benchmark Results (Before vs. After Indexing)", level=2)
    my_rows = [
        [
            r["id"], r["title"], f"{r['before_ms']:.2f} ms", f"{r['after_ms']:.2f} ms",
            f"{r['speedup_x']}x", f"{r['latency_reduction_pct']}%"
        ]
        for r in mysql_bench.get("benchmarks", [])
    ]
    add_docx_table(doc, ["ID", "Query Workload", "Before Index", "After Index", "Speedup", "Reduction"], my_rows)

    my_chart = os.path.join(DIAG_DIR, "mysql_benchmark_chart.png")
    if os.path.exists(my_chart):
        doc.add_picture(my_chart, width=Inches(6.5))

    doc.add_heading("5.2 MongoDB 9.0 Benchmark Results (Before vs. After Indexing)", level=2)
    mg_rows = [
        [
            r["id"], r["title"], f"{r['before_ms']:.2f} ms", f"{r['after_ms']:.2f} ms",
            f"{r['speedup_x']}x", f"{r['before_docs_examined']:,} -> {r['after_docs_examined']:,}"
        ]
        for r in mongo_bench.get("benchmarks", [])
    ]
    add_docx_table(doc, ["ID", "MongoDB Query", "Before (ms)", "After (ms)", "Speedup", "Docs Examined"], mg_rows)

    mg_chart = os.path.join(DIAG_DIR, "mongodb_benchmark_chart.png")
    if os.path.exists(mg_chart):
        doc.add_picture(mg_chart, width=Inches(6.4))

    # Chapter 6
    doc.add_page_break()
    doc.add_heading("6. Dashboard Application, Screenshots & Conclusion", level=1)
    doc.add_paragraph(
        "The live Flask web application (`app/server.py`) connects simultaneously to MySQL 8.0 (:3308) and MongoDB 9.0 (:27018) "
        "to present real-time KPIs, monthly sales trends, an interactive MongoDB specification inspector, "
        "ACID transaction order checkout, low-stock alerts, and live benchmark comparisons."
    )
    shots = [
        ("01_dashboard_overview.png", "Screenshot 1: Sales Overview KPIs, Monthly Revenue Trend & Category Breakdown"),
        ("02_catalog_mongodb_specs.png", "Screenshot 2: Relational Catalog Search & MongoDB Document Inspector"),
        ("03_orders_transactions_stock.png", "Screenshot 3: ACID Order Checkout (sp_place_order) & Low-Stock Reorder Alerts"),
        ("04_index_benchmark_explorer.png", "Screenshot 4: MySQL 8.0 & MongoDB 9.0 Indexing Benchmark Explorer"),
    ]
    for fname, cap_txt in shots:
        sp = os.path.join(SHOT_DIR, fname)
        if os.path.exists(sp):
            doc.add_picture(sp, width=Inches(6.5))
            cap = doc.add_paragraph(cap_txt)
            cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            cap.runs[0].italic = True
            cap.runs[0].font.size = Pt(9)

    doc.add_heading("6.1 Conclusion", level=2)
    doc.add_paragraph(
        "CartNova demonstrates how relational ACID transactions and NoSQL document flexibility complement each other "
        "in real-world e-commerce systems. Proper composite, covering, multikey, and full-text indexing yielded massive "
        "latency and scan reductions across both MySQL 8.0 (300k+ rows) and MongoDB 9.0 (50k docs)."
    )

    doc.save(out_path)


def build_pdf(out_path, mysql_bench, mongo_bench, sales_data, mysql_log, mongo_log):
    doc = SimpleDocTemplate(
        out_path, pagesize=A4,
        rightMargin=44, leftMargin=44, topMargin=46, bottomMargin=46
    )
    styles = getSampleStyleSheet()
    title_s = ParagraphStyle("T", parent=styles["Title"], fontSize=21, textColor=colors.HexColor("#0f172a"), spaceAfter=8)
    sub_s = ParagraphStyle("Sub", parent=styles["Normal"], fontSize=11, textColor=colors.HexColor("#475569"), alignment=1, spaceAfter=18)
    h1_s = ParagraphStyle("H1", parent=styles["Heading1"], fontSize=14.5, textColor=colors.HexColor("#1e3a8a"), spaceBefore=10, spaceAfter=6)
    h2_s = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=11.5, textColor=colors.HexColor("#0f172a"), spaceBefore=8, spaceAfter=4)
    body_s = ParagraphStyle("B", parent=styles["Normal"], fontSize=9.5, leading=13.5, textColor=colors.HexColor("#1e293b"), spaceAfter=6)
    code_s = ParagraphStyle("C", parent=styles["Code"], fontSize=7.2, leading=9.2, backColor=colors.HexColor("#f1f5f9"), textColor=colors.HexColor("#0f172a"))

    def rl_table(data, col_widths=None):
        t = RLTable(data, colWidths=col_widths, repeatRows=1)
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e3a8a")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8.2),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e1")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        return t

    story = []
    story.append(Spacer(1, 0.9 * inch))
    story.append(Paragraph("ADVANCED DATABASE MANAGEMENT SYSTEMS (ADBMS)<br/>CAPSTONE PROJECT REPORT", ParagraphStyle("Eyebrow", parent=body_s, alignment=1, fontSize=11, textColor=colors.HexColor("#2563eb"), fontName="Helvetica-Bold")))
    story.append(Spacer(1, 0.2 * inch))
    story.append(Paragraph("CartNova: Online Shopping Management System", title_s))
    story.append(Paragraph("Hybrid Polyglot Persistence Architecture Using MySQL 8.0 (InnoDB) &amp; MongoDB 9.0 (WiredTiger)", sub_s))
    story.append(rl_table([
        ["Field", "Project Details"],
        ["Project Topic", "1. Online Shopping Management System"],
        ["Student Name", "[Enter Your Full Name]"],
        ["Roll Number", "[Enter Your Roll No]"],
        ["Primary RDBMS", "MySQL 8.0.46 InnoDB (8 Normalized 3NF Tables, Port 3308)"],
        ["NoSQL Store", "MongoDB 9.0.8 WiredTiger (`product_specs`, Port 27018)"],
        ["Submission Date", "November 30, 2026"],
    ], col_widths=[1.8 * inch, 4.9 * inch]))
    story.append(PageBreak())

    story.append(Paragraph("1. Problem Statement &amp; System Modules", h1_s))
    story.append(Paragraph(
        "CartNova solves the dual challenge of e-commerce data management: enforcing ACID consistency across customer orders, "
        "warehouse inventory, and payments while supporting flexible, category-specific product specifications. "
        "It integrates five core modules: Customer Management, Product &amp; Category Management, Order &amp; Payment Management, "
        "Stock &amp; Supplier Management, and Monthly Sales Analytics.", body_s
    ))

    story.append(Paragraph("2. Architecture, ER Diagram &amp; Relational Schema", h1_s))
    for img_name, w_in in [("system_architecture.png", 6.5), ("er_diagram.png", 6.6), ("relational_schema.png", 6.6)]:
        p_img = os.path.join(DIAG_DIR, img_name)
        if os.path.exists(p_img):
            story.append(RLImage(p_img, width=w_in * inch, height=(w_in * 0.56) * inch))
            story.append(Spacer(1, 8))

    story.append(PageBreak())
    story.append(Paragraph("3. SQL Implementation &amp; Monthly Sales Reports", h1_s))
    story.append(Paragraph(
        "MySQL 8.0 implements all 8 suggested tables (CATEGORY, SUPPLIER, CUSTOMER, PRODUCT, INVENTORY, ORDERS, ORDER_DETAILS, PAYMENT), "
        "3 stock/refund triggers, 4 analytical views, and `sp_place_order` using START TRANSACTION and SELECT ... FOR UPDATE.", body_s
    ))
    monthly = sales_data.get("monthly_sales", [])
    if monthly:
        m_data = [["Month", "Orders", "Units", "Gross Subtotal", "Tax", "Net Revenue", "Avg Order"]] + [
            [m["sales_month"], str(m["total_orders"]), str(m["total_units_sold"]),
             f"{m['gross_subtotal']:,.2f}", f"{m['total_tax']:,.2f}",
             f"{m['net_revenue']:,.2f}", f"{m['avg_order_value']:,.2f}"]
            for m in monthly
        ]
        story.append(rl_table(m_data))
        story.append(Spacer(1, 10))
    sales_chart = os.path.join(DIAG_DIR, "monthly_sales_chart.png")
    if os.path.exists(sales_chart):
        story.append(RLImage(sales_chart, width=6.6 * inch, height=2.6 * inch))
    story.append(Spacer(1, 8))
    story.append(Preformatted(mysql_log[:1700], code_s))

    story.append(PageBreak())
    story.append(Paragraph("4. MongoDB Implementation (Product Specifications)", h1_s))
    story.append(Paragraph(
        "MongoDB 9.0 stores 30 heterogeneous product spec documents in `product_specs` linked 1:1 with MySQL `PRODUCT`. "
        "Queries demonstrate nested attribute filtering, multikey tag matching, `$group` &amp; `$unwind` pipelines, and atomic `$push` review updates.", body_s
    ))
    story.append(Preformatted(mongo_log[:1800], code_s))

    story.append(PageBreak())
    story.append(Paragraph("5. Indexing &amp; Query Performance Benchmarks", h1_s))
    story.append(Paragraph(
        f"Benchmarks ran live against {mysql_bench.get('total_rows', 0):,} MySQL rows and {mongo_bench.get('total_docs', 0):,} MongoDB documents.", body_s
    ))
    my_tbl = [["ID", "MySQL Query Workload", "Before (ms)", "After (ms)", "Speedup", "Reduction"]] + [
        [r["id"], r["title"], f"{r['before_ms']:.2f}", f"{r['after_ms']:.2f}", f"{r['speedup_x']}x", f"{r['latency_reduction_pct']}%"]
        for r in mysql_bench.get("benchmarks", [])
    ]
    story.append(rl_table(my_tbl, col_widths=[0.4*inch, 2.8*inch, 0.9*inch, 0.85*inch, 0.8*inch, 0.85*inch]))
    story.append(Spacer(1, 8))
    if os.path.exists(os.path.join(DIAG_DIR, "mysql_benchmark_chart.png")):
        story.append(RLImage(os.path.join(DIAG_DIR, "mysql_benchmark_chart.png"), width=6.3 * inch, height=2.9 * inch))

    story.append(Spacer(1, 10))
    mg_tbl = [["ID", "MongoDB Query Workload", "Before (ms)", "After (ms)", "Speedup", "Docs Examined"]] + [
        [r["id"], r["title"], f"{r['before_ms']:.2f}", f"{r['after_ms']:.2f}", f"{r['speedup_x']}x", f"{r['before_docs_examined']:,} -> {r['after_docs_examined']:,}"]
        for r in mongo_bench.get("benchmarks", [])
    ]
    story.append(rl_table(mg_tbl, col_widths=[0.4*inch, 2.5*inch, 0.85*inch, 0.8*inch, 0.75*inch, 1.4*inch]))
    story.append(Spacer(1, 8))
    if os.path.exists(os.path.join(DIAG_DIR, "mongodb_benchmark_chart.png")):
        story.append(RLImage(os.path.join(DIAG_DIR, "mongodb_benchmark_chart.png"), width=6.3 * inch, height=2.9 * inch))

    story.append(PageBreak())
    story.append(Paragraph("6. Live Dashboard Screenshots", h1_s))
    for fname in [
        "01_dashboard_overview.png",
        "02_catalog_mongodb_specs.png",
        "03_orders_transactions_stock.png",
        "04_index_benchmark_explorer.png",
    ]:
        sp = os.path.join(SHOT_DIR, fname)
        if os.path.exists(sp):
            story.append(RLImage(sp, width=6.5 * inch, height=3.8 * inch))
            story.append(Spacer(1, 10))

    doc.build(story)


def main():
    os.makedirs(SUB_DIR, exist_ok=True)
    mysql_bench = load_json(os.path.join(DIAG_DIR, "mysql_benchmark_results.json"), {})
    mongo_bench = load_json(os.path.join(DIAG_DIR, "mongo_benchmark_results.json"), {})
    sales_data = load_json(os.path.join(DIAG_DIR, "sales_summary_export.json"), {})
    mysql_log = load_text(os.path.join(DIAG_DIR, "mysql_execution_outputs.txt"), 3200)
    mongo_log = load_text(os.path.join(DIAG_DIR, "mongodb_execution_outputs.txt"), 3200)

    docx_sub = os.path.join(SUB_DIR, "Name_RollNo_Report.docx")
    pdf_sub = os.path.join(SUB_DIR, "Name_RollNo_Report.pdf")
    build_docx(docx_sub, mysql_bench, mongo_bench, sales_data, mysql_log, mongo_log)
    build_pdf(pdf_sub, mysql_bench, mongo_bench, sales_data, mysql_log, mongo_log)

    # Convenience root copies matching "Save your file as Name_RollNo"
    import shutil
    shutil.copyfile(docx_sub, os.path.join(PROJ_ROOT, "Name_RollNo.docx"))
    shutil.copyfile(pdf_sub, os.path.join(PROJ_ROOT, "Name_RollNo.pdf"))
    print("Generated DOCX and PDF reports successfully.")


if __name__ == "__main__":
    main()
