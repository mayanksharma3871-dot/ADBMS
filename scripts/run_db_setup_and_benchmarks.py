"""
CartNova: Online Shopping Management System (ADBMS Capstone Project)
File: scripts/run_db_setup_and_benchmarks.py

Initializes local MySQL 8.0 (port 3308) and MongoDB 9.0 (port 27018),
executes all SQL and MongoDB scripts, saves authentic CLI execution outputs,
exports monthly sales data for charts, and runs the 300k-row MySQL & 50k-doc
MongoDB indexing benchmarks.
"""

import json
import os
import subprocess
import sys
import time
import pymysql
from pymongo import MongoClient

PROJ_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SQL_DIR = os.path.join(PROJ_ROOT, "sql")
MONGO_DIR = os.path.join(PROJ_ROOT, "mongodb")
DIAG_DIR = os.path.join(PROJ_ROOT, "diagrams")
MYSQL_LOCAL = os.path.join(PROJ_ROOT, "mysql_local")
MYSQL_DATA = os.path.join(MYSQL_LOCAL, "data")
MYSQL_INI = os.path.join(MYSQL_LOCAL, "my.ini")
MONGO_DATA = os.path.join(PROJ_ROOT, "mongodb_local", "data")

MYSQLD_EXE = r"C:\Program Files\MySQL\MySQL Server 8.0\bin\mysqld.exe"
MYSQL_EXE = r"C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe"
MYSQLADMIN_EXE = r"C:\Program Files\MySQL\MySQL Server 8.0\bin\mysqladmin.exe"
MONGOD_EXE = r"C:\Program Files\MongoDB\Server\9.0\bin\mongod.exe"
MONGOSH_EXE = r"C:\Program Files\MongoDB\mongosh-2.14.2-win32-x64\bin\mongosh.exe"


def wait_for_mysql(port=3308, timeout=30):
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            conn = pymysql.connect(host="127.0.0.1", port=port, user="root", password="")
            conn.close()
            return True
        except Exception:
            time.sleep(0.5)
    raise RuntimeError("MySQL did not become ready in time.")


def wait_for_mongo(port=27018, timeout=30):
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            client = MongoClient(f"mongodb://127.0.0.1:{port}/", serverSelectionTimeoutMS=1000)
            client.admin.command("ping")
            client.close()
            return True
        except Exception:
            time.sleep(0.5)
    raise RuntimeError("MongoDB did not become ready in time.")


def run_mysql_file(sql_file):
    cmd = [
        MYSQL_EXE,
        "--host=127.0.0.1",
        "--port=3308",
        "--user=root",
        "--default-character-set=utf8mb4",
        "--table",
    ]
    with open(sql_file, "r", encoding="utf-8") as f:
        sql_content = f.read()
    res = subprocess.run(cmd, input=sql_content, text=True, capture_output=True, encoding="utf-8")
    if res.returncode != 0:
        raise RuntimeError(f"MySQL failed on {sql_file}:\n{res.stderr}\n{res.stdout}")
    return res.stdout


def run_mongosh_file(js_file):
    cmd = [MONGOSH_EXE, "--quiet", "mongodb://127.0.0.1:27018/", js_file]
    res = subprocess.run(cmd, text=True, capture_output=True, encoding="utf-8")
    if res.returncode != 0:
        raise RuntimeError(f"mongosh failed on {js_file}:\n{res.stderr}\n{res.stdout}")
    return res.stdout


def export_summary_json():
    conn = pymysql.connect(
        host="127.0.0.1", port=3308, user="root", password="",
        database="online_shopping_db", cursorclass=pymysql.cursors.DictCursor
    )
    cur = conn.cursor()
    cur.execute("SELECT * FROM v_monthly_sales_summary ORDER BY sales_month")
    monthly = cur.fetchall()
    cur.execute("""
        SELECT c.category_name, COUNT(DISTINCT od.order_id) AS orders_count,
               SUM(od.quantity) AS units_sold, ROUND(SUM(od.line_total), 2) AS net_sales
        FROM ORDER_DETAILS od
        JOIN ORDERS o ON od.order_id = o.order_id
        JOIN PRODUCT p ON od.product_id = p.product_id
        JOIN CATEGORY c ON p.category_id = c.category_id
        WHERE o.order_status <> 'Cancelled'
        GROUP BY c.category_name ORDER BY net_sales DESC
    """)
    categories = cur.fetchall()
    cur.execute("SELECT * FROM v_low_stock_alerts")
    low_stock = cur.fetchall()
    conn.close()

    def conv(rows):
        out = []
        for r in rows:
            out.append({k: float(v) if hasattr(v, "as_tuple") else v for k, v in r.items()})
        return out

    with open(os.path.join(DIAG_DIR, "sales_summary_export.json"), "w", encoding="utf-8") as f:
        json.dump(
            {"monthly_sales": conv(monthly), "category_sales": conv(categories), "low_stock": conv(low_stock)},
            f,
            indent=2,
        )

    client = MongoClient("mongodb://127.0.0.1:27018/")
    docs = list(client["online_shopping_db"]["product_specs"].find({}, {"_id": 1, "product_id": 1, "sku": 1, "product_name": 1, "category_name": 1, "brand": 1, "price_inr": 1, "specs": 1, "tags": 1, "rating_summary": 1}).limit(6))
    with open(os.path.join(MONGO_DIR, "export_sample_specs.json"), "w", encoding="utf-8") as f:
        json.dump(docs, f, indent=2)
    client.close()


def main():
    os.makedirs(DIAG_DIR, exist_ok=True)
    os.makedirs(MYSQL_DATA, exist_ok=True)
    os.makedirs(MONGO_DATA, exist_ok=True)

    # Initialize MySQL data directory if empty
    if not os.path.exists(os.path.join(MYSQL_DATA, "mysql")):
        print("Initializing portable MySQL 8.0 data directory...")
        init_res = subprocess.run(
            [MYSQLD_EXE, f"--defaults-file={MYSQL_INI}", "--initialize-insecure"],
            text=True, capture_output=True
        )
        if init_res.returncode != 0:
            raise RuntimeError(f"mysqld init failed:\n{init_res.stderr}\n{init_res.stdout}")

    mysqld_proc = None
    mongod_proc = None
    mysql_log_f = None
    mongo_log_f = None
    try:
        print("Starting MySQL 8.0 on 127.0.0.1:3308...")
        mysql_log_f = open(os.path.join(MYSQL_LOCAL, "mysqld_console.log"), "w", encoding="utf-8")
        mysqld_proc = subprocess.Popen(
            [MYSQLD_EXE, f"--defaults-file={MYSQL_INI}", "--console"],
            stdout=mysql_log_f, stderr=subprocess.STDOUT
        )
        wait_for_mysql(3308)
        print("MySQL 8.0 ready!")

        print("Starting MongoDB 9.0 on 127.0.0.1:27018...")
        mongo_log_path = os.path.join(PROJ_ROOT, "mongodb_local", "mongod.log")
        mongod_proc = subprocess.Popen(
            [MONGOD_EXE, "--dbpath", MONGO_DATA, "--port", "27018", "--bind_ip", "127.0.0.1", "--logpath", mongo_log_path],
            stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT
        )
        wait_for_mongo(27018)
        print("MongoDB 9.0 ready!")

        # Execute MySQL SQL scripts
        mysql_logs = []
        for fname in [
            "01_schema_ddl.sql",
            "02_sample_data.sql",
            "03_queries_and_reports.sql",
            "04_indexes_and_benchmark.sql",
        ]:
            print(f"Running MySQL script: {fname}")
            out = run_mysql_file(os.path.join(SQL_DIR, fname))
            mysql_logs.append(f"===== {fname} =====\n{out}\n")
        with open(os.path.join(DIAG_DIR, "mysql_execution_outputs.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(mysql_logs))

        # Execute MongoDB scripts
        mongo_logs = []
        for fname in [
            "01_product_specs_setup.js",
            "02_queries_and_aggregations.js",
            "03_indexes_and_benchmark.js",
        ]:
            print(f"Running MongoDB script: {fname}")
            out = run_mongosh_file(os.path.join(MONGO_DIR, fname))
            mongo_logs.append(f"===== {fname} =====\n{out}\n")
        with open(os.path.join(DIAG_DIR, "mongodb_execution_outputs.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(mongo_logs))

        # Export summary JSONs before benchmarks
        export_summary_json()

        # Run Bulk Benchmarks
        print("Running MySQL 300k-row indexing benchmark...")
        r1 = subprocess.run([sys.executable, os.path.join(SQL_DIR, "05_bulk_seed_and_benchmark.py")], text=True, capture_output=True)
        print(r1.stdout)
        if r1.returncode != 0:
            raise RuntimeError(r1.stderr)

        print("Running MongoDB 50k-doc indexing benchmark...")
        r2 = subprocess.run([sys.executable, os.path.join(MONGO_DIR, "04_bulk_seed_and_benchmark.py")], text=True, capture_output=True)
        print(r2.stdout)
        if r2.returncode != 0:
            raise RuntimeError(r2.stderr)

        print("ALL DATABASE SCRIPTS AND BENCHMARKS COMPLETED SUCCESSFULLY!")

    finally:
        if mysqld_proc is not None:
            print("Shutting down MySQL 8.0 cleanly...")
            subprocess.run([MYSQLADMIN_EXE, "--host=127.0.0.1", "--port=3308", "--user=root", "shutdown"], capture_output=True)
            mysqld_proc.wait(timeout=15)
        if mongod_proc is not None:
            print("Shutting down MongoDB 9.0 cleanly...")
            mongod_proc.terminate()
            try:
                mongod_proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                mongod_proc.kill()
        if mysql_log_f is not None:
            mysql_log_f.close()


if __name__ == "__main__":
    main()
