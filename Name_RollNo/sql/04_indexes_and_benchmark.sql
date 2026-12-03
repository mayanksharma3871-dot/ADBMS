-- ============================================================================
-- CartNova: Online Shopping Management System (ADBMS Capstone Project)
-- File: 04_indexes_and_benchmark.sql
-- Purpose: Create production secondary indexes for product search,
--          customer order history, and monthly sales reporting, and inspect
--          execution plans via EXPLAIN ANALYZE on online_shopping_db.
-- ============================================================================

USE online_shopping_db;

-- Secondary Indexes for Product Search, Order Tracking & Sales Reporting
CREATE INDEX idx_product_cat_brand_price
    ON PRODUCT (category_id, brand, unit_price);

CREATE FULLTEXT INDEX ft_product_search
    ON PRODUCT (product_name, brand);

CREATE INDEX idx_orders_status_date_total
    ON ORDERS (order_status, order_date, total_amount);

CREATE INDEX idx_orders_customer_date
    ON ORDERS (customer_id, order_date DESC);

CREATE INDEX idx_od_order_product_cover
    ON ORDER_DETAILS (order_id, product_id, quantity, line_total);

CREATE INDEX idx_payment_method_status
    ON PAYMENT (payment_method, payment_status, amount_paid);

-- Show created indexes
SHOW INDEX FROM PRODUCT;
SHOW INDEX FROM ORDERS;

-- Execution plan checks
EXPLAIN ANALYZE
SELECT product_id, sku, product_name, brand, unit_price
FROM PRODUCT
WHERE category_id = 6 AND brand = 'NovaTech' AND unit_price BETWEEN 50000 AND 90000;

EXPLAIN ANALYZE
SELECT product_id, product_name, unit_price
FROM PRODUCT
WHERE MATCH(product_name, brand) AGAINST('+NovaBook +OLED' IN BOOLEAN MODE);

EXPLAIN ANALYZE
SELECT DATE_FORMAT(order_date, '%Y-%m') AS sales_month, COUNT(*) AS orders_cnt, SUM(total_amount) AS revenue
FROM ORDERS
WHERE order_status = 'Delivered' AND order_date BETWEEN '2026-01-01' AND '2026-12-31'
GROUP BY sales_month;
