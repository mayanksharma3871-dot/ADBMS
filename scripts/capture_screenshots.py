"""
CartNova: Online Shopping Management System (ADBMS Capstone Project)
File: scripts/capture_screenshots.py

Starts local MySQL 8.0 (:3308), MongoDB 9.0 (:27018), and Flask dashboard (:5055)
in one managed session, verifies live API endpoints, captures crisp 1440x920
headless Chrome screenshots of all 4 dashboard tabs into `screenshots/`, and
cleanly shuts down all processes.
"""

import os
import subprocess
import sys
import time
import urllib.request
import pymysql
from pymongo import MongoClient

PROJ_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOT_DIR = os.path.join(PROJ_ROOT, "screenshots")
MYSQL_LOCAL = os.path.join(PROJ_ROOT, "mysql_local")
MYSQL_INI = os.path.join(MYSQL_LOCAL, "my.ini")
MONGO_DATA = os.path.join(PROJ_ROOT, "mongodb_local", "data")
MONGO_LOG = os.path.join(PROJ_ROOT, "mongodb_local", "mongod.log")

MYSQLD_EXE = r"C:\Program Files\MySQL\MySQL Server 8.0\bin\mysqld.exe"
MYSQLADMIN_EXE = r"C:\Program Files\MySQL\MySQL Server 8.0\bin\mysqladmin.exe"
MONGOD_EXE = r"C:\Program Files\MongoDB\Server\9.0\bin\mongod.exe"
CHROME_EXE = r"C:\Program Files\Google\Chrome\Application\chrome.exe"


def wait_mysql():
    for _ in range(40):
        try:
            c = pymysql.connect(host="127.0.0.1", port=3308, user="root", password="")
            c.close()
            return
        except Exception:
            time.sleep(0.5)
    raise RuntimeError("MySQL timeout")


def wait_mongo():
    for _ in range(40):
        try:
            c = MongoClient("mongodb://127.0.0.1:27018/", serverSelectionTimeoutMS=1000)
            c.admin.command("ping")
            c.close()
            return
        except Exception:
            time.sleep(0.5)
    raise RuntimeError("MongoDB timeout")


def wait_http(url):
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    last_err = None
    for _ in range(40):
        try:
            with opener.open(url, timeout=3) as resp:
                if resp.status == 200:
                    return resp.read().decode("utf-8")
        except Exception as e:
            last_err = str(e)
            time.sleep(0.4)
    raise RuntimeError(f"Flask timeout on {url}: {last_err}")


def main():
    os.makedirs(SHOT_DIR, exist_ok=True)
    chrome_prof = os.path.join(PROJ_ROOT, ".chrome_shot_prof")
    os.makedirs(chrome_prof, exist_ok=True)

    mysql_log_f = open(os.path.join(MYSQL_LOCAL, "mysqld_console.log"), "a", encoding="utf-8")
    flask_log_f = open(os.path.join(PROJ_ROOT, "app", "flask_shot.log"), "w", encoding="utf-8")
    mysqld_proc = None
    mongod_proc = None
    flask_proc = None

    try:
        mysqld_proc = subprocess.Popen(
            [MYSQLD_EXE, f"--defaults-file={MYSQL_INI}", "--console"],
            stdout=mysql_log_f, stderr=subprocess.STDOUT
        )
        wait_mysql()

        mongod_proc = subprocess.Popen(
            [MONGOD_EXE, "--dbpath", MONGO_DATA, "--port", "27018", "--bind_ip", "127.0.0.1", "--logpath", MONGO_LOG],
            stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT
        )
        wait_mongo()

        flask_proc = subprocess.Popen(
            [sys.executable, os.path.join(PROJ_ROOT, "app", "server.py")],
            stdout=flask_log_f, stderr=subprocess.STDOUT
        )
        overview_json = wait_http("http://127.0.0.1:5055/api/overview")
        print("Verified live Flask /api/overview:", overview_json[:180], "...")

        tabs = [
            ("overview", "01_dashboard_overview.png"),
            ("catalog", "02_catalog_mongodb_specs.png"),
            ("orders", "03_orders_transactions_stock.png"),
            ("benchmarks", "04_index_benchmark_explorer.png"),
        ]
        for tab, fname in tabs:
            out_png = os.path.join(SHOT_DIR, fname)
            if os.path.exists(out_png):
                os.remove(out_png)
            cmd = [
                CHROME_EXE,
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                f"--user-data-dir={chrome_prof}",
                "--window-size=1440,920",
                "--virtual-time-budget=4000",
                f"--screenshot={out_png}",
                f"http://127.0.0.1:5055/?tab={tab}",
            ]
            subprocess.run(cmd, capture_output=True, text=True)
            exists = os.path.exists(out_png) and os.path.getsize(out_png) > 5000
            print(f"Screenshot {fname}: {'OK' if exists else 'FAILED'}")

    finally:
        if flask_proc is not None:
            flask_proc.terminate()
            flask_proc.wait(timeout=5)
        if mysqld_proc is not None:
            subprocess.run([MYSQLADMIN_EXE, "--host=127.0.0.1", "--port=3308", "--user=root", "shutdown"], capture_output=True)
            mysqld_proc.wait(timeout=15)
        if mongod_proc is not None:
            mongod_proc.terminate()
            mongod_proc.wait(timeout=10)
        mysql_log_f.close()
        flask_log_f.close()


if __name__ == "__main__":
    main()
