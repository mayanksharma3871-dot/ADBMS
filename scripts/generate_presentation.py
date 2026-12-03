"""
CartNova: Online Shopping Management System (ADBMS Capstone Project)
File: scripts/generate_presentation.py

Generates a polished 12-slide widescreen PPTX presentation:
  - Name_RollNo/Name_RollNo_Presentation.pptx
  - Name_RollNo_Presentation.pptx (root copy)
"""

import json
import os
import shutil
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

PROJ_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIAG_DIR = os.path.join(PROJ_ROOT, "diagrams")
SHOT_DIR = os.path.join(PROJ_ROOT, "screenshots")
SUB_DIR = os.path.join(PROJ_ROOT, "Name_RollNo")


def load_json(path):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def add_header(slide, title, subtitle=""):
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.05))
    bar.fill.solid()
    bar.fill.fore_color.rgb = RGBColor(15, 23, 42)
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.14), Inches(12.2), Inches(0.82))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(24)
    p.font.bold = True
    p.font.color.rgb = RGBColor(255, 255, 255)
    if subtitle:
        p2 = tf.add_paragraph()
        p2.text = subtitle
        p2.font.size = Pt(12)
        p2.font.color.rgb = RGBColor(148, 163, 184)


def add_bullets(slide, left, top, width, height, items, font_size=15):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, (head, desc) in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(10)
        r1 = p.add_run()
        r1.text = f"• {head}: " if desc else f"• {head}"
        r1.font.bold = True
        r1.font.size = Pt(font_size)
        r1.font.color.rgb = RGBColor(15, 23, 42)
        if desc:
            r2 = p.add_run()
            r2.text = desc
            r2.font.size = Pt(font_size)
            r2.font.color.rgb = RGBColor(51, 65, 85)


def add_table(slide, left, top, width, height, headers, rows, font_size=11):
    tbl_shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(width), Inches(height))
    tbl = tbl_shape.table
    for c, h in enumerate(headers):
        cell = tbl.cell(0, c)
        cell.text = str(h)
        cell.fill.solid()
        cell.fill.fore_color.rgb = RGBColor(30, 58, 138)
        for p in cell.text_frame.paragraphs:
            for r in p.runs:
                r.font.bold = True
                r.font.size = Pt(font_size)
                r.font.color.rgb = RGBColor(255, 255, 255)
    for r_idx, row in enumerate(rows):
        for c, val in enumerate(row):
            cell = tbl.cell(r_idx + 1, c)
            cell.text = str(val)
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor(248, 250, 252) if r_idx % 2 else RGBColor(255, 255, 255)
            for p in cell.text_frame.paragraphs:
                for run in p.runs:
                    run.font.size = Pt(font_size)
                    run.font.color.rgb = RGBColor(30, 41, 59)


def main():
    os.makedirs(SUB_DIR, exist_ok=True)
    mysql_bench = load_json(os.path.join(DIAG_DIR, "mysql_benchmark_results.json"))
    mongo_bench = load_json(os.path.join(DIAG_DIR, "mongo_benchmark_results.json"))
    sales_data = load_json(os.path.join(DIAG_DIR, "sales_summary_export.json"))

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # Slide 1: Title Slide
    s1 = prs.slides.add_slide(blank)
    bg = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = RGBColor(15, 23, 42)
    bg.line.fill.background()

    accent = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.5), Inches(0.14), Inches(4.2))
    accent.fill.solid()
    accent.fill.fore_color.rgb = RGBColor(59, 130, 246)
    accent.line.fill.background()

    tb = s1.shapes.add_textbox(Inches(1.2), Inches(1.5), Inches(11.2), Inches(4.5))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "ADBMS CAPSTONE PROJECT"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = RGBColor(96, 165, 250)

    p2 = tf.add_paragraph()
    p2.text = "CartNova: Online Shopping Management System"
    p2.font.size = Pt(38)
    p2.font.bold = True
    p2.font.color.rgb = RGBColor(255, 255, 255)
    p2.space_before = Pt(12)

    p3 = tf.add_paragraph()
    p3.text = "Polyglot Persistence with MySQL 8.0 (InnoDB) & MongoDB 9.0 (WiredTiger)"
    p3.font.size = Pt(20)
    p3.font.color.rgb = RGBColor(203, 213, 225)
    p3.space_before = Pt(10)

    p4 = tf.add_paragraph()
    p4.text = "\nSubmitted By: [Your Name]   |   Roll No: [Your Roll No]\nDate: November 30, 2026"
    p4.font.size = Pt(16)
    p4.font.color.rgb = RGBColor(148, 163, 184)
    p4.space_before = Pt(28)

    # Slide 2: Problem Statement & Objectives
    s2 = prs.slides.add_slide(blank)
    add_header(s2, "1. Problem Statement & Objectives", "Balancing ACID Order Integrity with Flexible Product Specifications")
    add_bullets(s2, 0.7, 1.45, 5.8, 5.4, [
        ("Problem Statement", "Manage products, customers, suppliers, inventory, orders, and payments for an online storefront while supporting heterogeneous product specs and monthly analytics."),
        ("Why Polyglot Persistence?", "Relational tables guarantee ACID transactions for orders and stock; MongoDB eliminates rigid EAV schemas for diverse product attributes."),
        ("5 Core Modules", "Customer Management, Product & Category Management, Order & Payment, Stock & Supplier Control, Monthly Sales Reporting."),
        ("Key ADBMS Features", "3NF Schema, Self-Referencing Categories, Triggers, Stored Procedures with FOR UPDATE, Aggregation Pipelines & Index Benchmarks."),
    ], font_size=14)
    add_table(s2, 6.9, 1.5, 5.8, 4.8, ["Component", "Technology Choice"], [
        ["Relational DB", "MySQL 8.0.46 (InnoDB, Port 3308)"],
        ["NoSQL DB", "MongoDB 9.0.8 (WiredTiger, Port 27018)"],
        ["Backend API", "Python 3.14 + Flask 3.1 + PyMySQL + PyMongo"],
        ["Frontend UI", "HTML5, CSS3, Responsive Vanilla JS + Canvas"],
        ["Benchmark Scale", "300,060 MySQL rows & 50,000 MongoDB docs"],
    ], font_size=13)

    # Slide 3: System Architecture
    s3 = prs.slides.add_slide(blank)
    add_header(s3, "2. Polyglot System Architecture", "3-Tier Design Integrating MySQL 8.0 & MongoDB 9.0")
    arch_p = os.path.join(DIAG_DIR, "system_architecture.png")
    if os.path.exists(arch_p):
        s3.shapes.add_picture(arch_p, Inches(0.8), Inches(1.25), width=Inches(11.7))

    # Slide 4: ER Diagram
    s4 = prs.slides.add_slide(blank)
    add_header(s4, "3. Entity-Relationship (ER) Diagram", "All 8 Core Tables + 1:1 Polyglot Link to MongoDB `product_specs`")
    er_p = os.path.join(DIAG_DIR, "er_diagram.png")
    if os.path.exists(er_p):
        s4.shapes.add_picture(er_p, Inches(1.0), Inches(1.2), width=Inches(11.3))

    # Slide 5: Relational Schema & 3NF
    s5 = prs.slides.add_slide(blank)
    add_header(s5, "4. Relational Schema & 3NF Normalization", "Strict Referential Integrity, CHECK Constraints & Zero Transitive Dependencies")
    rs_p = os.path.join(DIAG_DIR, "relational_schema.png")
    if os.path.exists(rs_p):
        s5.shapes.add_picture(rs_p, Inches(1.0), Inches(1.22), width=Inches(11.3))

    # Slide 6: SQL Implementation
    s6 = prs.slides.add_slide(blank)
    add_header(s6, "5. SQL Implementation: Views, Triggers & ACID Transactions", "Concurrency-Safe Checkout & Automated Warehouse Stock Control")
    add_bullets(s6, 0.7, 1.4, 5.9, 5.5, [
        ("Stored Procedure (sp_place_order)", "Executes START TRANSACTION, acquires pessimistic row lock via SELECT ... FOR UPDATE on INVENTORY, verifies stock, writes ORDERS + ORDER_DETAILS + PAYMENT, awards loyalty points, and COMMITs or ROLLBACKs."),
        ("Triggers", "trg_before_order_detail_insert blocks overselling; trg_after_order_detail_insert deducts stock; trg_after_order_cancel_restore restocks & refunds cancelled orders."),
        ("Reporting Views", "v_monthly_sales_summary, v_product_catalog_stock, v_low_stock_alerts, v_customer_lifetime_value."),
        ("Window Functions & CTEs", "Uses LAG() OVER (ORDER BY sales_month) for Month-over-Month revenue growth and RANK() for top customers."),
    ], font_size=14)
    add_table(s6, 6.9, 1.5, 5.8, 4.7, ["Database Object", "Purpose"], [
        ["CATEGORY..PAYMENT", "8 normalized InnoDB tables with CHECKs"],
        ["sp_place_order", "ACID checkout with FOR UPDATE locking"],
        ["3 Stock Triggers", "Prevent negative stock & auto-restock"],
        ["4 Analytical Views", "Monthly sales, alerts, catalog & CLV"],
        ["6 Secondary Indexes", "Composite B-Tree, Covering & FULLTEXT"],
    ], font_size=13)

    # Slide 7: Monthly Sales Report
    s7 = prs.slides.add_slide(blank)
    add_header(s7, "6. Monthly Sales & Category Revenue Report", "Real Aggregated Output from `v_monthly_sales_summary` (Jan–Nov 2026)")
    sc_p = os.path.join(DIAG_DIR, "monthly_sales_chart.png")
    if os.path.exists(sc_p):
        s7.shapes.add_picture(sc_p, Inches(0.55), Inches(1.35), width=Inches(12.2))

    # Slide 8: MongoDB Implementation
    s8 = prs.slides.add_slide(blank)
    add_header(s8, "7. MongoDB Implementation (`product_specs`)", "Storing Heterogeneous Category Specifications Without Null-Sparse Columns")
    add_bullets(s8, 0.65, 1.4, 6.1, 5.5, [
        ("Why MongoDB for Specs?", "Laptops need processor/RAM/display, Footwear needs UK sizes & heel drop, Kitchen Appliances need wattage & pressure—impossible cleanly in 1 fixed SQL table."),
        ("Embedded Structures", "Stores nested `specs` object, `variants[]` array, `highlights[]`, searchable `tags[]`, `rating_summary`, and `recent_reviews[]`."),
        ("Aggregation Pipelines", "$group category price/rating stats, $unwind tag frequency analysis, and $text relevance scoring."),
        ("Atomic Updates", "updateOne with $push (new review) + $inc (review counters) in a single atomic document write."),
    ], font_size=14)
    add_table(s8, 7.0, 1.5, 5.7, 4.9, ["Category", "Custom MongoDB Attributes"], [
        ["Laptops & Tablets", "processor, ram_gb, storage, display{panel, hz}"],
        ["Audio & Wearables", "driver_size_mm, anc_db, codecs[], ip_rating"],
        ["Apparel & Footwear", "fabric, gsm, fit_type, available_sizes[]"],
        ["Kitchen Appliances", "pump_pressure_bar, power_watts, energy_stars"],
        ["Books & Fitness", "isbn_13, pages, weight_range_kg, tension_lbs"],
    ], font_size=12)

    # Slide 9: MySQL Benchmark
    s9 = prs.slides.add_slide(blank)
    add_header(s9, "8. MySQL 8.0 Indexing Benchmark (300,060 Rows)", "Measured Latency Before vs. After Composite, Covering & FULLTEXT Indexes")
    mb_p = os.path.join(DIAG_DIR, "mysql_benchmark_chart.png")
    if os.path.exists(mb_p):
        s9.shapes.add_picture(mb_p, Inches(0.5), Inches(1.3), width=Inches(6.6))
    my_rows = [
        [r["id"], r["title"][:28], f"{r['before_ms']:.2f}", f"{r['after_ms']:.2f}", f"{r['speedup_x']}x"]
        for r in mysql_bench.get("benchmarks", [])
    ]
    if my_rows:
        add_table(s9, 7.25, 1.5, 5.6, 4.6, ["ID", "Query", "Before", "After", "Gain"], my_rows, font_size=11)

    # Slide 10: MongoDB Benchmark
    s10 = prs.slides.add_slide(blank)
    add_header(s10, "9. MongoDB 9.0 Indexing Benchmark (50,000 Docs)", "Compound, Multikey, Sparse Nested & Weighted Text Indexes")
    mg_p = os.path.join(DIAG_DIR, "mongodb_benchmark_chart.png")
    if os.path.exists(mg_p):
        s10.shapes.add_picture(mg_p, Inches(0.5), Inches(1.3), width=Inches(6.4))
    mg_rows = [
        [r["id"], r["title"][:24], f"{r['before_ms']:.2f}", f"{r['after_ms']:.2f}", f"{r['speedup_x']}x", f"{r['after_docs_examined']:,}"]
        for r in mongo_bench.get("benchmarks", [])
    ]
    if mg_rows:
        add_table(s10, 7.05, 1.5, 5.8, 4.5, ["ID", "Query", "Bef(ms)", "Aft(ms)", "Gain", "Docs"], mg_rows, font_size=11)

    # Slide 11: Screenshots 1 & 2
    s11 = prs.slides.add_slide(blank)
    add_header(s11, "10. Live Dashboard: Sales Overview & MongoDB Catalog", "Captured from Running Flask + MySQL 8.0 + MongoDB 9.0 Application")
    sh1 = os.path.join(SHOT_DIR, "01_dashboard_overview.png")
    sh2 = os.path.join(SHOT_DIR, "02_catalog_mongodb_specs.png")
    if os.path.exists(sh1):
        s11.shapes.add_picture(sh1, Inches(0.45), Inches(1.45), width=Inches(6.05))
    if os.path.exists(sh2):
        s11.shapes.add_picture(sh2, Inches(6.8), Inches(1.45), width=Inches(6.05))

    # Slide 12: Screenshots 3 & 4 + Conclusion
    s12 = prs.slides.add_slide(blank)
    add_header(s12, "11. Live Dashboard: ACID Transactions, Benchmarks & Conclusion", "End-to-End Verification Across Relational & NoSQL Workloads")
    sh3 = os.path.join(SHOT_DIR, "03_orders_transactions_stock.png")
    sh4 = os.path.join(SHOT_DIR, "04_index_benchmark_explorer.png")
    if os.path.exists(sh3):
        s12.shapes.add_picture(sh3, Inches(0.45), Inches(1.35), width=Inches(6.05))
    if os.path.exists(sh4):
        s12.shapes.add_picture(sh4, Inches(6.8), Inches(1.35), width=Inches(6.05))
    add_bullets(s12, 0.55, 5.45, 12.2, 1.7, [
        ("Key Takeaway", "Polyglot persistence + targeted indexing delivered dramatic query speedups across 300k+ SQL rows & 50k NoSQL docs while preserving strict ACID order integrity."),
    ], font_size=14)

    out_sub = os.path.join(SUB_DIR, "Name_RollNo_Presentation.pptx")
    prs.save(out_sub)
    shutil.copyfile(out_sub, os.path.join(PROJ_ROOT, "Name_RollNo_Presentation.pptx"))
    print("Generated PPTX presentation:", out_sub)


if __name__ == "__main__":
    main()
