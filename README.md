# CartNova — Online Shopping Management System (ADBMS Capstone Project)

> **Hybrid Polyglot Persistence Architecture**: MySQL 8.0 (ACID Relational Core) + MongoDB 9.0 (Heterogeneous Product Specifications)

## 1. Project Overview
CartNova manages customers, suppliers, hierarchical categories, products, warehouse inventory, transactional orders, payments, and monthly sales analytics for an online shopping platform.

- **Relational Core (MySQL 8.0.46 InnoDB)**: 8 normalized (3NF) tables (`CATEGORY`, `SUPPLIER`, `CUSTOMER`, `PRODUCT`, `INVENTORY`, `ORDERS`, `ORDER_DETAILS`, `PAYMENT`), reporting views, stock-control triggers, and an ACID stored procedure (`sp_place_order` using `START TRANSACTION` + `FOR UPDATE`).
- **NoSQL Document Store (MongoDB 9.0.8 WiredTiger)**: `product_specs` collection storing category-specific product specifications (laptops, audio, smartphones, apparel, kitchen appliances, books, fitness), product variants, highlights, tags, and verified customer reviews.
- **Indexing & Query Performance Benchmarks**: Real measured `EXPLAIN ANALYZE` (MySQL across 300,000+ rows) and `executionStats` (MongoDB across 50,000 documents) comparisons before vs. after indexing.

## 2. Folder Structure
- `sql/`: Relational DDL, sample data, analytical queries, index definitions, and bulk MySQL benchmark script.
- `mongodb/`: Product specification seed scripts, aggregation pipelines, index benchmarks, and sample JSON export.
- `app/`: Flask REST backend (`server.py`) and interactive dashboard UI (`static/`).
- `diagrams/`: ER diagram, relational schema, architecture diagram, benchmark charts, and captured DB outputs.
- `screenshots/`: Real captured screenshots of the live web dashboard across all 4 tabs.
- `Name_RollNo/`: Ready-to-upload submission bundle (`Name_RollNo_Report.docx`, `Name_RollNo_Report.pdf`, `Name_RollNo_Presentation.pptx`, code, diagrams, and screenshots).

## 3. Running Locally
1. Load `sql/01_schema_ddl.sql`, `sql/02_sample_data.sql`, and `sql/04_indexes_and_benchmark.sql` into MySQL 8.0 (`127.0.0.1:3306`, user `root`, password `1122`).
2. Ensure MongoDB (`127.0.0.1:27017`) is running and execute `mongosh` scripts in `mongodb/`.
3. Run `python app/server.py`, then open `http://127.0.0.1:5055`.
