"""
CartNova: Online Shopping Management System (ADBMS Capstone Project)
File: mongodb/04_bulk_seed_and_benchmark.py

Seeds 50,000 heterogeneous product specification documents into an isolated
MongoDB collection `online_shopping_bench.product_specs_bench` on port 27018,
benchmarks 4 realistic query patterns BEFORE vs AFTER indexing using real
`explain("executionStats")` metrics, and writes results to:
  - diagrams/mongo_benchmark_results.json
"""

import json
import os
import random
import time
from pymongo import MongoClient, ASCENDING, DESCENDING, TEXT

PROJ_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_JSON = os.path.join(PROJ_ROOT, "diagrams", "mongo_benchmark_results.json")
MONGO_URI = "mongodb://127.0.0.1:27018/"

CATEGORIES = ["Laptops", "Audio", "Smartphones", "Apparel", "Kitchen"]
BRANDS = ["NovaTech", "ApexSound", "Zenith", "VastraLoom", "HomeEase", "PulseGear"]
TAG_POOL = [
    "wireless", "bluetooth", "noise-cancelling", "oled", "fast-charging",
    "ergonomic", "smart-home", "breathable", "marathon", "waterproof"
]
PROCESSORS = ["Intel Core Ultra 7", "AMD Ryzen 9", "Snapdragon 8 Gen 3", "NovaSilicon M3"]
FABRICS = ["100% Flax Linen", "Merino Wool", "Organic Cotton"]


def seed_docs(col, total_docs=50000):
    rng = random.Random(101)
    col.drop()
    batch = []
    for i in range(1, total_docs + 1):
        cat = CATEGORIES[i % len(CATEGORIES)]
        brand = BRANDS[i % len(BRANDS)]
        price = rng.randint(799, 130000)
        rating = round(rng.uniform(3.4, 5.0), 2)
        tags = rng.sample(TAG_POOL, 3)

        if cat == "Laptops":
            specs = {
                "processor": rng.choice(PROCESSORS),
                "ram_gb": rng.choice([8, 16, 32, 64]),
                "storage_gb": rng.choice([256, 512, 1024]),
                "refresh_rate_hz": rng.choice([60, 120, 144, 240]),
            }
        elif cat == "Audio":
            specs = {
                "driver_size_mm": rng.choice([10, 11, 40, 50]),
                "anc_db": rng.choice([35, 42, 48]),
                "battery_life_hours": rng.choice([24, 38, 60]),
            }
        elif cat == "Smartphones":
            specs = {
                "ram_gb": rng.choice([6, 8, 12, 16]),
                "battery_mah": rng.choice([4500, 5000, 5400]),
                "charging_watts": rng.choice([33, 67, 100]),
            }
        elif cat == "Apparel":
            specs = {
                "fabric": rng.choice(FABRICS),
                "fit_type": rng.choice(["Regular", "Slim", "Relaxed"]),
                "available_sizes": ["S", "M", "L", "XL"],
            }
        else:
            specs = {
                "power_watts": rng.choice([1000, 1450, 1700]),
                "energy_rating_stars": rng.choice([3, 4, 5]),
                "capacity_liters": round(rng.uniform(1.5, 6.5), 1),
            }

        doc = {
            "product_id": i,
            "sku": f"BENCH-{i:06d}",
            "product_name": f"{brand} {cat} {'Ergonomic' if i % 25 == 0 else 'Pro'} Edition {i}",
            "category_name": cat,
            "brand": brand,
            "price_inr": price,
            "specs": specs,
            "tags": tags,
            "highlights": [f"Premium {brand} design", "QuantumAudio Dolby Ready" if i % 40 == 0 else "24-Month Warranty"],
            "rating_summary": {"avg_rating": rating, "total_reviews": rng.randint(5, 600)},
        }
        batch.append(doc)
        if len(batch) == 5000:
            col.insert_many(batch, ordered=False)
            batch = []
    if batch:
        col.insert_many(batch, ordered=False)
    return col.count_documents({})


def run_explain(col, query_filter, sort_spec=None, runs=3):
    # Warm-up (full result set, no limit short-circuit)
    cur = col.find(query_filter)
    if sort_spec:
        cur = cur.sort(sort_spec)
    list(cur)

    wall_times = []
    for _ in range(runs):
        t0 = time.perf_counter()
        cur = col.find(query_filter)
        if sort_spec:
            cur = cur.sort(sort_spec)
        list(cur)
        wall_times.append((time.perf_counter() - t0) * 1000.0)

    exp_cur = col.find(query_filter)
    if sort_spec:
        exp_cur = exp_cur.sort(sort_spec)
    exp = exp_cur.explain()
    stats = exp.get("executionStats", {})
    plan = exp.get("queryPlanner", {}).get("winningPlan", {})

    def extract_stage(node):
        if not isinstance(node, dict):
            return "UNKNOWN"
        s = node.get("stage", "")
        if "inputStage" in node:
            return f"{s} -> {extract_stage(node['inputStage'])}"
        if "inputStages" in node and node["inputStages"]:
            return f"{s} -> ({extract_stage(node['inputStages'][0])})"
        return s

    return {
        "avg_wall_ms": round(sum(wall_times) / len(wall_times), 3),
        "exec_time_ms": stats.get("executionTimeMillis", 0),
        "n_returned": stats.get("nReturned", 0),
        "docs_examined": stats.get("totalDocsExamined", 0),
        "keys_examined": stats.get("totalKeysExamined", 0),
        "winning_plan": extract_stage(plan),
    }


def main():
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
    db = client["online_shopping_bench"]
    col = db["product_specs_bench"]

    print("1. Seeding 50,000 heterogeneous documents into MongoDB...")
    t0 = time.perf_counter()
    total_docs = seed_docs(col, 50000)
    seed_secs = round(time.perf_counter() - t0, 2)
    print(f"   Seeded {total_docs:,} docs in {seed_secs}s.")

    tests = [
        {
            "id": "M1",
            "title": "Category + Brand + Price Range Search",
            "before_filter": {"category_name": "Audio", "brand": "ApexSound", "price_inr": {"$gte": 5000, "$lte": 25000}},
            "after_filter": {"category_name": "Audio", "brand": "ApexSound", "price_inr": {"$gte": 5000, "$lte": 25000}},
            "sort_spec": None,
            "index_desc": "{ category_name: 1, brand: 1, price_inr: 1 }",
        },
        {
            "id": "M2",
            "title": "Multikey Array Tag + High Rating Sort",
            "before_filter": {"tags": "noise-cancelling", "rating_summary.avg_rating": {"$gte": 4.92}},
            "after_filter": {"tags": "noise-cancelling", "rating_summary.avg_rating": {"$gte": 4.92}},
            "sort_spec": [("rating_summary.avg_rating", DESCENDING)],
            "index_desc": "{ tags: 1, 'rating_summary.avg_rating': -1 }",
        },
        {
            "id": "M3",
            "title": "Nested Attribute Query (Laptops 64GB RAM)",
            "before_filter": {"category_name": "Laptops", "specs.ram_gb": 64},
            "after_filter": {"category_name": "Laptops", "specs.ram_gb": 64},
            "sort_spec": None,
            "index_desc": "{ category_name: 1, 'specs.ram_gb': 1 } (sparse)",
        },
        {
            "id": "M4",
            "title": "Full-Text Search (Regex Scan vs Text Index)",
            "before_filter": {"highlights": {"$regex": "QuantumAudio", "$options": "i"}},
            "after_filter": {"$text": {"$search": "QuantumAudio"}},
            "sort_spec": None,
            "index_desc": "{ product_name: 'text', highlights: 'text', tags: 'text' }",
        },
    ]

    print("2. Running BEFORE-index MongoDB explain benchmarks...")
    before = {}
    for t in tests:
        before[t["id"]] = run_explain(col, t["before_filter"], t["sort_spec"])
        print(f"   {t['id']} BEFORE: {before[t['id']]['avg_wall_ms']} ms | docsExamined={before[t['id']]['docs_examined']} | plan={before[t['id']]['winning_plan']}")

    print("3. Creating MongoDB indexes...")
    t_idx = time.perf_counter()
    col.create_index([("category_name", ASCENDING), ("brand", ASCENDING), ("price_inr", ASCENDING)], name="idx_m_cat_brand_price")
    col.create_index([("tags", ASCENDING), ("rating_summary.avg_rating", DESCENDING)], name="idx_m_tags_rating")
    col.create_index([("category_name", ASCENDING), ("specs.ram_gb", ASCENDING)], name="idx_m_cat_ram", sparse=True)
    col.create_index([("product_name", TEXT), ("highlights", TEXT), ("tags", TEXT)], name="idx_m_fulltext", weights={"product_name": 10, "tags": 5, "highlights": 3})
    idx_secs = round(time.perf_counter() - t_idx, 2)
    print(f"   Created 4 MongoDB indexes in {idx_secs}s.")

    print("4. Running AFTER-index MongoDB explain benchmarks...")
    combined = []
    for t in tests:
        aft = run_explain(col, t["after_filter"], t["sort_spec"])
        bef = before[t["id"]]
        speedup = round(bef["avg_wall_ms"] / max(aft["avg_wall_ms"], 0.001), 2)
        doc_reduction = round((1.0 - aft["docs_examined"] / max(bef["docs_examined"], 1)) * 100.0, 2)
        print(f"   {t['id']} AFTER : {aft['avg_wall_ms']} ms | docsExamined={aft['docs_examined']} | speedup={speedup}x | plan={aft['winning_plan']}")
        combined.append({
            "id": t["id"],
            "title": t["title"],
            "index_spec": t["index_desc"],
            "before_ms": bef["avg_wall_ms"],
            "after_ms": aft["avg_wall_ms"],
            "speedup_x": speedup,
            "before_docs_examined": bef["docs_examined"],
            "after_docs_examined": aft["docs_examined"],
            "docs_reduction_pct": doc_reduction,
            "before_keys_examined": bef["keys_examined"],
            "after_keys_examined": aft["keys_examined"],
            "before_plan": bef["winning_plan"],
            "after_plan": aft["winning_plan"],
        })

    payload = {
        "database": "online_shopping_bench",
        "collection": "product_specs_bench",
        "engine": "MongoDB 9.0.8 WiredTiger",
        "total_docs": total_docs,
        "seed_seconds": seed_secs,
        "index_build_seconds": idx_secs,
        "benchmarks": combined,
    }
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    print(f"Saved MongoDB benchmark results to {OUT_JSON}")
    client.close()


if __name__ == "__main__":
    main()
