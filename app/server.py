"""
CartNova: Online Shopping Management System (ADBMS Capstone Project)
File: app/server.py

Polyglot Persistence Flask Backend connecting:
  - MySQL 8.0 (127.0.0.1:3308) -> ACID relational data, stock triggers, stored procedures, monthly sales
  - MongoDB 9.0 (127.0.0.1:27018) -> Heterogeneous product specifications, variants, tags & reviews
"""

import datetime
import decimal
import json
import os
from flask import Flask, jsonify, request, send_from_directory
import pymysql
import pymysql.cursors
from pymongo import MongoClient

APP_DIR = os.path.dirname(os.path.abspath(__file__))
PROJ_ROOT = os.path.dirname(APP_DIR)
STATIC_DIR = os.path.join(APP_DIR, "static")
DIAG_DIR = os.path.join(PROJ_ROOT, "diagrams")

MYSQL_CFG = {
    "host": os.environ.get("MYSQL_HOST", "127.0.0.1"),
    "port": int(os.environ.get("MYSQL_PORT", "3306")),
    "user": os.environ.get("MYSQL_USER", "root"),
    "password": os.environ.get("MYSQL_PASSWORD", "1122"),
    "database": "online_shopping_db",
    "charset": "utf8mb4",
    "cursorclass": pymysql.cursors.DictCursor,
    "autocommit": False,
}

MONGO_URI = os.environ.get("MONGO_URI", "mongodb://127.0.0.1:27017/")
mongo_client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=3000)
mongo_db = mongo_client["online_shopping_db"]

app = Flask(__name__, static_folder=STATIC_DIR, static_url_path="")


def json_safe(obj):
    if isinstance(obj, list):
        return [json_safe(x) for x in obj]
    if isinstance(obj, dict):
        return {k: json_safe(v) for k, v in obj.items()}
    if isinstance(obj, decimal.Decimal):
        return float(obj)
    if isinstance(obj, (datetime.datetime, datetime.date)):
        return obj.isoformat(sep=" ")
    return obj


def get_mysql():
    return pymysql.connect(**MYSQL_CFG)


@app.route("/")
def index():
    return send_from_directory(STATIC_DIR, "index.html")


@app.route("/api/overview")
def api_overview():
    conn = get_mysql()
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT
                COUNT(*) AS total_orders,
                ROUND(COALESCE(SUM(CASE WHEN order_status <> 'Cancelled' THEN total_amount ELSE 0 END), 0), 2) AS total_revenue,
                ROUND(COALESCE(AVG(CASE WHEN order_status <> 'Cancelled' THEN total_amount END), 0), 2) AS avg_order_value
            FROM ORDERS
        """)
        order_kpis = cur.fetchone()

        cur.execute("SELECT COUNT(*) AS total_products FROM PRODUCT WHERE is_active = TRUE")
        prod_kpi = cur.fetchone()

        cur.execute("SELECT COUNT(*) AS total_customers FROM CUSTOMER WHERE is_active = TRUE")
        cust_kpi = cur.fetchone()

        cur.execute("SELECT COUNT(*) AS low_stock_count FROM v_low_stock_alerts")
        stock_kpi = cur.fetchone()

        cur.execute("SELECT * FROM v_monthly_sales_summary ORDER BY sales_month")
        monthly_sales = cur.fetchall()

        cur.execute("""
            SELECT c.category_name, COUNT(DISTINCT od.order_id) AS orders_count,
                   SUM(od.quantity) AS units_sold, ROUND(SUM(od.line_total), 2) AS net_sales
            FROM ORDER_DETAILS od
            JOIN ORDERS o ON od.order_id = o.order_id
            JOIN PRODUCT p ON od.product_id = p.product_id
            JOIN CATEGORY c ON p.category_id = c.category_id
            WHERE o.order_status <> 'Cancelled'
            GROUP BY c.category_name
            ORDER BY net_sales DESC
        """)
        category_sales = cur.fetchall()

        cur.execute("""
            SELECT payment_method, COUNT(*) AS txn_count, ROUND(SUM(amount_paid), 2) AS total_amount
            FROM PAYMENT
            WHERE payment_status = 'Success'
            GROUP BY payment_method
            ORDER BY total_amount DESC
        """)
        payment_mix = cur.fetchall()

        mongo_docs_count = mongo_db["product_specs"].count_documents({})

        return jsonify(json_safe({
            "kpis": {
                **order_kpis,
                **prod_kpi,
                **cust_kpi,
                **stock_kpi,
                "mongo_specs_count": mongo_docs_count,
            },
            "monthly_sales": monthly_sales,
            "category_sales": category_sales,
            "payment_mix": payment_mix,
        }))
    finally:
        conn.close()


@app.route("/api/products")
def api_products():
    q = (request.args.get("q") or "").strip()
    cat = (request.args.get("category") or "").strip()
    conn = get_mysql()
    try:
        cur = conn.cursor()
        sql = "SELECT * FROM v_product_catalog_stock WHERE 1=1"
        params = []
        if q:
            sql += " AND (product_name LIKE %s OR brand LIKE %s OR sku LIKE %s)"
            like = f"%{q}%"
            params.extend([like, like, like])
        if cat:
            sql += " AND category_name = %s"
            params.append(cat)
        sql += " ORDER BY product_id ASC"
        cur.execute(sql, params)
        products = cur.fetchall()

        specs_map = {
            doc["product_id"]: doc
            for doc in mongo_db["product_specs"].find({}, {"_id": 1, "product_id": 1, "specs": 1, "tags": 1, "highlights": 1, "variants": 1, "rating_summary": 1, "recent_reviews": 1})
        }
        for p in products:
            p["mongo_doc"] = specs_map.get(p["product_id"], {})

        cur.execute("SELECT DISTINCT category_name FROM CATEGORY ORDER BY category_name")
        categories = [r["category_name"] for r in cur.fetchall()]
        return jsonify(json_safe({"products": products, "categories": categories}))
    finally:
        conn.close()


@app.route("/api/orders")
def api_orders():
    conn = get_mysql()
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT o.order_id, o.order_number, c.full_name AS customer_name, c.loyalty_tier,
                   o.order_date, o.order_status, o.shipping_city, o.total_amount,
                   p.payment_method, p.payment_status, p.transaction_ref
            FROM ORDERS o
            JOIN CUSTOMER c ON o.customer_id = c.customer_id
            LEFT JOIN PAYMENT p ON o.order_id = p.order_id
            ORDER BY o.order_id DESC
            LIMIT 25
        """)
        orders = cur.fetchall()

        cur.execute("SELECT * FROM v_low_stock_alerts")
        low_stock = cur.fetchall()

        cur.execute("""
            SELECT customer_id, full_name, city, loyalty_tier, completed_orders, total_spent
            FROM v_customer_lifetime_value
            ORDER BY total_spent DESC
            LIMIT 10
        """)
        top_customers = cur.fetchall()

        cur.execute("SELECT customer_id, full_name, city FROM CUSTOMER ORDER BY full_name")
        customers = cur.fetchall()

        cur.execute("SELECT product_id, product_name, effective_price, qty_on_hand FROM v_product_catalog_stock ORDER BY product_name")
        product_choices = cur.fetchall()

        return jsonify(json_safe({
            "orders": orders,
            "low_stock": low_stock,
            "top_customers": top_customers,
            "customers": customers,
            "product_choices": product_choices,
        }))
    finally:
        conn.close()


@app.route("/api/orders/place", methods=["POST"])
def api_place_order():
    data = request.get_json(force=True)
    customer_id = int(data["customer_id"])
    product_id = int(data["product_id"])
    quantity = int(data["quantity"])
    payment_method = str(data.get("payment_method", "UPI"))

    conn = get_mysql()
    try:
        cur = conn.cursor()
        cur.execute("SET @out_oid = 0, @out_msg = ''")
        cur.execute(
            "CALL sp_place_order(%s, %s, %s, %s, @out_oid, @out_msg)",
            (customer_id, product_id, quantity, payment_method),
        )
        cur.execute("SELECT @out_oid AS order_id, @out_msg AS message")
        res = cur.fetchone()
        conn.commit()
        status_code = 200 if res["order_id"] and res["order_id"] > 0 else 400
        return jsonify(json_safe(res)), status_code
    finally:
        conn.close()


@app.route("/api/benchmarks")
def api_benchmarks():
    mysql_path = os.path.join(DIAG_DIR, "mysql_benchmark_results.json")
    mongo_path = os.path.join(DIAG_DIR, "mongo_benchmark_results.json")
    mysql_data = {}
    mongo_data = {}
    if os.path.exists(mysql_path):
        with open(mysql_path, "r", encoding="utf-8") as f:
            mysql_data = json.load(f)
    if os.path.exists(mongo_path):
        with open(mongo_path, "r", encoding="utf-8") as f:
            mongo_data = json.load(f)
    return jsonify({"mysql": mysql_data, "mongodb": mongo_data})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5055, debug=False)
