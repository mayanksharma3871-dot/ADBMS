"""
CartNova: Online Shopping Management System (ADBMS Capstone Project)
File: sql/05_bulk_seed_and_benchmark.py

Seeds 300,000+ realistic relational rows into an isolated benchmark schema
`online_shopping_bench` on local MySQL 8.0 (port 3308), measures query
execution latency (average of 3 warm runs) and EXPLAIN ANALYZE plans BEFORE
and AFTER secondary indexing, and exports results to:
  - diagrams/mysql_benchmark_results.json
"""

import datetime
import json
import os
import random
import time
import pymysql

PROJ_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_JSON = os.path.join(PROJ_ROOT, "diagrams", "mysql_benchmark_results.json")

MYSQL_CFG = {
    "host": "127.0.0.1",
    "port": 3308,
    "user": "root",
    "password": "",
    "charset": "utf8mb4",
}

BRANDS = ["NovaTech", "ApexSound", "Zenith", "VastraLoom", "StrideCraft", "HomeEase", "Lexicon", "PulseGear"]
CITIES = ["Bengaluru", "Mumbai", "Delhi", "Chennai", "Hyderabad", "Pune", "Kolkata", "Jaipur"]
TIERS = ["Bronze", "Silver", "Gold", "Platinum"]
STATUSES = ["Delivered", "Delivered", "Delivered", "Delivered", "Shipped", "Confirmed", "Cancelled"]
METHODS = ["UPI", "Credit Card", "Debit Card", "Net Banking", "Wallet", "COD"]
ADJECTIVES = ["Pro", "Ultra", "Air", "Smart", "Wireless", "Ergonomic", "Studio", "Prime", "Lite", "Max"]
NOUNS = ["Laptop", "Headphones", "Smartwatch", "Sneakers", "Air Fryer", "Speaker", "Charger", "Router", "Tablet", "Keyboard"]


def create_bench_schema(cur):
    cur.execute("DROP DATABASE IF EXISTS online_shopping_bench")
    cur.execute("CREATE DATABASE online_shopping_bench CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
    cur.execute("USE online_shopping_bench")

    # Note: Foreign key constraints omitted in *_bench tables intentionally so MySQL
    # does NOT auto-create hidden secondary FK indexes before the "No Index" baseline run!
    cur.execute("""
        CREATE TABLE CATEGORY (
            category_id INT AUTO_INCREMENT PRIMARY KEY,
            category_name VARCHAR(80) NOT NULL,
            tax_rate_pct DECIMAL(5,2) NOT NULL
        ) ENGINE=InnoDB
    """)
    cur.execute("""
        CREATE TABLE SUPPLIER (
            supplier_id INT AUTO_INCREMENT PRIMARY KEY,
            supplier_name VARCHAR(120) NOT NULL,
            city VARCHAR(60) NOT NULL
        ) ENGINE=InnoDB
    """)
    cur.execute("""
        CREATE TABLE CUSTOMER (
            customer_id INT AUTO_INCREMENT PRIMARY KEY,
            full_name VARCHAR(120) NOT NULL,
            email VARCHAR(140) NOT NULL,
            city VARCHAR(60) NOT NULL,
            loyalty_tier VARCHAR(20) NOT NULL,
            registered_at DATE NOT NULL
        ) ENGINE=InnoDB
    """)
    cur.execute("""
        CREATE TABLE PRODUCT (
            product_id INT AUTO_INCREMENT PRIMARY KEY,
            sku VARCHAR(32) NOT NULL,
            product_name VARCHAR(160) NOT NULL,
            category_id INT NOT NULL,
            supplier_id INT NOT NULL,
            brand VARCHAR(80) NOT NULL,
            unit_price DECIMAL(10,2) NOT NULL
        ) ENGINE=InnoDB
    """)
    cur.execute("""
        CREATE TABLE INVENTORY (
            inventory_id INT AUTO_INCREMENT PRIMARY KEY,
            product_id INT NOT NULL,
            warehouse_code VARCHAR(20) NOT NULL,
            qty_on_hand INT NOT NULL,
            reorder_level INT NOT NULL
        ) ENGINE=InnoDB
    """)
    cur.execute("""
        CREATE TABLE ORDERS (
            order_id INT AUTO_INCREMENT PRIMARY KEY,
            order_number VARCHAR(32) NOT NULL,
            customer_id INT NOT NULL,
            order_date DATETIME NOT NULL,
            order_status VARCHAR(20) NOT NULL,
            shipping_city VARCHAR(60) NOT NULL,
            total_amount DECIMAL(12,2) NOT NULL
        ) ENGINE=InnoDB
    """)
    cur.execute("""
        CREATE TABLE ORDER_DETAILS (
            order_detail_id INT AUTO_INCREMENT PRIMARY KEY,
            order_id INT NOT NULL,
            product_id INT NOT NULL,
            quantity INT NOT NULL,
            unit_price DECIMAL(10,2) NOT NULL,
            line_total DECIMAL(12,2) NOT NULL
        ) ENGINE=InnoDB
    """)
    cur.execute("""
        CREATE TABLE PAYMENT (
            payment_id INT AUTO_INCREMENT PRIMARY KEY,
            order_id INT NOT NULL,
            payment_method VARCHAR(30) NOT NULL,
            payment_status VARCHAR(20) NOT NULL,
            amount_paid DECIMAL(12,2) NOT NULL
        ) ENGINE=InnoDB
    """)


def bulk_seed(conn, cur):
    rng = random.Random(42)

    cur.executemany(
        "INSERT INTO CATEGORY (category_name, tax_rate_pct) VALUES (%s, %s)",
        [(f"Category {i}", 18.0 if i % 2 == 0 else 12.0) for i in range(1, 11)],
    )
    cur.executemany(
        "INSERT INTO SUPPLIER (supplier_name, city) VALUES (%s, %s)",
        [(f"Supplier Partner {i}", rng.choice(CITIES)) for i in range(1, 51)],
    )

    cust_rows = []
    base_reg = datetime.date(2024, 1, 1)
    for i in range(1, 10001):
        cust_rows.append((
            f"Customer {i}",
            f"cust{i}@shopmail.example",
            rng.choice(CITIES),
            rng.choice(TIERS),
            (base_reg + datetime.timedelta(days=rng.randint(0, 900))).isoformat(),
        ))
    cur.executemany(
        "INSERT INTO CUSTOMER (full_name, email, city, loyalty_tier, registered_at) VALUES (%s,%s,%s,%s,%s)",
        cust_rows,
    )

    prod_rows = []
    inv_rows = []
    for i in range(1, 25001):
        brand = rng.choice(BRANDS)
        adj = rng.choice(ADJECTIVES)
        noun = rng.choice(NOUNS)
        cat_id = rng.randint(1, 10)
        sup_id = rng.randint(1, 50)
        price = round(rng.uniform(499.0, 95000.0), 2)
        prod_rows.append((
            f"SKU-{i:06d}",
            f"{brand} {adj} {noun} Series-{i % 500}",
            cat_id,
            sup_id,
            brand,
            price,
        ))
        inv_rows.append((i, f"WH-{rng.choice(CITIES)[:3].upper()}", rng.randint(5, 250), 15))

    for start in range(0, len(prod_rows), 5000):
        cur.executemany(
            "INSERT INTO PRODUCT (sku, product_name, category_id, supplier_id, brand, unit_price) VALUES (%s,%s,%s,%s,%s,%s)",
            prod_rows[start:start + 5000],
        )
        cur.executemany(
            "INSERT INTO INVENTORY (product_id, warehouse_code, qty_on_hand, reorder_level) VALUES (%s,%s,%s,%s)",
            inv_rows[start:start + 5000],
        )

    order_rows = []
    pay_rows = []
    od_rows = []
    start_dt = datetime.datetime(2026, 1, 1, 8, 0, 0)
    for oid in range(1, 60001):
        cid = rng.randint(1, 10000)
        dt = start_dt + datetime.timedelta(minutes=oid * 7)
        status = rng.choice(STATUSES)
        city = rng.choice(CITIES)
        p1 = rng.randint(1, 25000)
        p2 = ((p1 + rng.randint(1, 500)) % 25000) + 1
        q1 = rng.randint(1, 3)
        q2 = rng.randint(1, 2)
        up1 = round(rng.uniform(800.0, 45000.0), 2)
        up2 = round(rng.uniform(500.0, 20000.0), 2)
        lt1 = round(up1 * q1, 2)
        lt2 = round(up2 * q2, 2)
        tot = round((lt1 + lt2) * 1.18, 2)

        order_rows.append((f"ORD-B-{oid:06d}", cid, dt.strftime("%Y-%m-%d %H:%M:%S"), status, city, tot))
        od_rows.append((oid, p1, q1, up1, lt1))
        od_rows.append((oid, p2, q2, up2, lt2))
        pay_rows.append((oid, rng.choice(METHODS), "Refunded" if status == "Cancelled" else "Success", tot))

    for start in range(0, len(order_rows), 5000):
        cur.executemany(
            "INSERT INTO ORDERS (order_number, customer_id, order_date, order_status, shipping_city, total_amount) VALUES (%s,%s,%s,%s,%s,%s)",
            order_rows[start:start + 5000],
        )
        cur.executemany(
            "INSERT INTO PAYMENT (order_id, payment_method, payment_status, amount_paid) VALUES (%s,%s,%s,%s)",
            pay_rows[start:start + 5000],
        )
    for start in range(0, len(od_rows), 10000):
        cur.executemany(
            "INSERT INTO ORDER_DETAILS (order_id, product_id, quantity, unit_price, line_total) VALUES (%s,%s,%s,%s,%s)",
            od_rows[start:start + 10000],
        )

    conn.commit()
    counts = {}
    for tbl in ["CATEGORY", "SUPPLIER", "CUSTOMER", "PRODUCT", "INVENTORY", "ORDERS", "ORDER_DETAILS", "PAYMENT"]:
        cur.execute(f"SELECT COUNT(*) FROM {tbl}")
        counts[tbl] = cur.fetchone()[0]
    return counts


def run_query_bench(cur, sql_text, runs=3):
    # Warm-up + 3 timed runs
    cur.execute(sql_text)
    rows = cur.fetchall()
    timings = []
    for _ in range(runs):
        t0 = time.perf_counter()
        cur.execute(sql_text)
        cur.fetchall()
        timings.append((time.perf_counter() - t0) * 1000.0)
    cur.execute(f"EXPLAIN ANALYZE {sql_text}")
    explain_lines = [r[0] for r in cur.fetchall()]
    return {
        "avg_ms": round(sum(timings) / len(timings), 3),
        "min_ms": round(min(timings), 3),
        "row_count": len(rows),
        "explain_analyze": "\n".join(explain_lines),
    }


def main():
    conn = pymysql.connect(**MYSQL_CFG)
    cur = conn.cursor()

    print("1. Creating benchmark schema and seeding 300,000+ rows...")
    t_seed = time.perf_counter()
    create_bench_schema(cur)
    counts = bulk_seed(conn, cur)
    seed_secs = round(time.perf_counter() - t_seed, 2)
    print(f"   Seeded {sum(counts.values()):,} rows in {seed_secs}s: {counts}")

    cur.execute("""
        SELECT customer_id FROM ORDERS
        GROUP BY customer_id
        ORDER BY COUNT(*) DESC
        LIMIT 1
    """)
    top_cid = cur.fetchone()[0]

    queries = [
        {
            "id": "Q1",
            "title": "Product Search (Category + Brand + Price Range)",
            "before_sql": """
                SELECT product_id, sku, product_name, brand, unit_price
                FROM PRODUCT
                WHERE category_id = 4 AND brand = 'NovaTech' AND unit_price BETWEEN 5000 AND 35000
            """,
            "after_sql": """
                SELECT product_id, sku, product_name, brand, unit_price
                FROM PRODUCT
                WHERE category_id = 4 AND brand = 'NovaTech' AND unit_price BETWEEN 5000 AND 35000
            """,
            "index_ddl": "CREATE INDEX idx_bench_prod_cat_brand_price ON PRODUCT (category_id, brand, unit_price);",
        },
        {
            "id": "Q2",
            "title": "Keyword Product Search (LIKE vs FULLTEXT Index)",
            "before_sql": """
                SELECT product_id, product_name, brand, unit_price
                FROM PRODUCT
                WHERE product_name LIKE '%Wireless%' AND product_name LIKE '%Headphones%'
            """,
            "after_sql": """
                SELECT product_id, product_name, brand, unit_price
                FROM PRODUCT
                WHERE MATCH(product_name, brand) AGAINST('+Wireless +Headphones' IN BOOLEAN MODE)
            """,
            "index_ddl": "CREATE FULLTEXT INDEX ft_bench_product ON PRODUCT (product_name, brand);",
        },
        {
            "id": "Q3",
            "title": "Monthly Sales Revenue Report (Covering Index)",
            "before_sql": """
                SELECT YEAR(order_date) AS yr, MONTH(order_date) AS mo, COUNT(*) AS orders_cnt, ROUND(SUM(total_amount),2) AS revenue
                FROM ORDERS
                WHERE order_status = 'Delivered' AND order_date >= '2026-03-01' AND order_date < '2026-08-01'
                GROUP BY YEAR(order_date), MONTH(order_date)
                ORDER BY yr, mo
            """,
            "after_sql": """
                SELECT YEAR(order_date) AS yr, MONTH(order_date) AS mo, COUNT(*) AS orders_cnt, ROUND(SUM(total_amount),2) AS revenue
                FROM ORDERS
                WHERE order_status = 'Delivered' AND order_date >= '2026-03-01' AND order_date < '2026-08-01'
                GROUP BY YEAR(order_date), MONTH(order_date)
                ORDER BY yr, mo
            """,
            "index_ddl": "CREATE INDEX idx_bench_orders_status_date_tot ON ORDERS (order_status, order_date, total_amount);",
        },
        {
            "id": "Q4",
            "title": "Customer Order History Lookup + Sort",
            "before_sql": f"""
                SELECT order_id, order_number, order_date, order_status, total_amount
                FROM ORDERS
                WHERE customer_id = {top_cid}
                ORDER BY order_date DESC
            """,
            "after_sql": f"""
                SELECT order_id, order_number, order_date, order_status, total_amount
                FROM ORDERS
                WHERE customer_id = {top_cid}
                ORDER BY order_date DESC
            """,
            "index_ddl": "CREATE INDEX idx_bench_orders_cust_date ON ORDERS (customer_id, order_date DESC);",
        },
        {
            "id": "Q5",
            "title": "Top Products Revenue Join (Date Window)",
            "before_sql": """
                SELECT p.product_id, p.product_name, SUM(od.quantity) AS units_sold, ROUND(SUM(od.line_total),2) AS rev
                FROM ORDERS o
                JOIN ORDER_DETAILS od ON o.order_id = od.order_id
                JOIN PRODUCT p ON od.product_id = p.product_id
                WHERE o.order_date >= '2026-06-01' AND o.order_date < '2026-06-15'
                GROUP BY p.product_id, p.product_name
                ORDER BY rev DESC
                LIMIT 10
            """,
            "after_sql": """
                SELECT p.product_id, p.product_name, SUM(od.quantity) AS units_sold, ROUND(SUM(od.line_total),2) AS rev
                FROM ORDERS o
                JOIN ORDER_DETAILS od ON o.order_id = od.order_id
                JOIN PRODUCT p ON od.product_id = p.product_id
                WHERE o.order_date >= '2026-06-01' AND o.order_date < '2026-06-15'
                GROUP BY p.product_id, p.product_name
                ORDER BY rev DESC
                LIMIT 10
            """,
            "index_ddl": "CREATE INDEX idx_bench_orders_date ON ORDERS (order_date); CREATE INDEX idx_bench_od_order_prod_cov ON ORDER_DETAILS (order_id, product_id, quantity, line_total);",
        },
    ]

    print("2. Running BEFORE-index benchmarks...")
    before_results = {}
    for q in queries:
        before_results[q["id"]] = run_query_bench(cur, q["before_sql"])
        print(f"   {q['id']} BEFORE: {before_results[q['id']]['avg_ms']} ms (rows={before_results[q['id']]['row_count']})")

    print("3. Creating secondary indexes...")
    t_idx = time.perf_counter()
    for q in queries:
        for stmt in q["index_ddl"].split(";"):
            stmt = stmt.strip()
            if stmt:
                cur.execute(stmt)
    cur.execute("ANALYZE TABLE PRODUCT, ORDERS, ORDER_DETAILS")
    cur.fetchall()
    idx_secs = round(time.perf_counter() - t_idx, 2)
    print(f"   Indexes built and analyzed in {idx_secs}s.")

    print("4. Running AFTER-index benchmarks...")
    combined = []
    for q in queries:
        after_res = run_query_bench(cur, q["after_sql"])
        bef = before_results[q["id"]]
        speedup = round(bef["avg_ms"] / max(after_res["avg_ms"], 0.001), 2)
        reduction = round((1.0 - after_res["avg_ms"] / max(bef["avg_ms"], 0.001)) * 100.0, 2)
        print(f"   {q['id']} AFTER : {after_res['avg_ms']} ms | Speedup: {speedup}x ({reduction}% faster)")
        combined.append({
            "id": q["id"],
            "title": q["title"],
            "index_ddl": q["index_ddl"],
            "before_ms": bef["avg_ms"],
            "after_ms": after_res["avg_ms"],
            "speedup_x": speedup,
            "latency_reduction_pct": reduction,
            "row_count": after_res["row_count"],
            "explain_before": bef["explain_analyze"],
            "explain_after": after_res["explain_analyze"],
        })

    payload = {
        "database": "online_shopping_bench",
        "engine": "MySQL 8.0.46 InnoDB",
        "total_rows": sum(counts.values()),
        "table_counts": counts,
        "seed_seconds": seed_secs,
        "index_build_seconds": idx_secs,
        "benchmarks": combined,
    }
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    print(f"Saved MySQL benchmark results to {OUT_JSON}")

    cur.close()
    conn.close()


if __name__ == "__main__":
    main()
