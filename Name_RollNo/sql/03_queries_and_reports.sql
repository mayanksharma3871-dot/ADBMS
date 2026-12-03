-- ============================================================================
-- CartNova: Online Shopping Management System (ADBMS Capstone Project)
-- File: 03_queries_and_reports.sql
-- Purpose: Analytical SQL Queries, Monthly Sales Reports, Window Functions,
--          Low Stock Reports, Customer LTV, and ACID Transaction Test
-- ============================================================================

USE online_shopping_db;

-- Query 1: Full Product Catalog with Category Hierarchy, Supplier & Stock Status
SELECT
    product_id,
    sku,
    product_name,
    category_name,
    brand,
    unit_price,
    effective_price,
    qty_on_hand,
    stock_status,
    mongo_spec_id
FROM v_product_catalog_stock
ORDER BY category_name, unit_price DESC
LIMIT 15;

-- Query 2: Monthly Sales Report with Month-over-Month (MoM) Growth (Window Function LAG)
WITH monthly AS (
    SELECT
        sales_month,
        total_orders,
        total_units_sold,
        net_revenue,
        avg_order_value
    FROM v_monthly_sales_summary
)
SELECT
    sales_month,
    total_orders,
    total_units_sold,
    net_revenue,
    avg_order_value,
    LAG(net_revenue) OVER (ORDER BY sales_month) AS prev_month_revenue,
    ROUND(
        (net_revenue - LAG(net_revenue) OVER (ORDER BY sales_month))
        / NULLIF(LAG(net_revenue) OVER (ORDER BY sales_month), 0) * 100,
        2
    ) AS mom_growth_pct
FROM monthly
ORDER BY sales_month;

-- Query 3: Category-Wise Revenue, Gross Margin & Share of Total Sales
WITH cat_sales AS (
    SELECT
        c.category_name,
        COUNT(DISTINCT od.order_id) AS orders_count,
        SUM(od.quantity) AS units_sold,
        ROUND(SUM(od.line_total), 2) AS net_sales,
        ROUND(SUM(od.line_total - (p.cost_price * od.quantity)), 2) AS gross_profit
    FROM ORDER_DETAILS od
    JOIN ORDERS o ON od.order_id = o.order_id
    JOIN PRODUCT p ON od.product_id = p.product_id
    JOIN CATEGORY c ON p.category_id = c.category_id
    WHERE o.order_status <> 'Cancelled'
    GROUP BY c.category_name
)
SELECT
    category_name,
    orders_count,
    units_sold,
    net_sales,
    gross_profit,
    ROUND(net_sales * 100.0 / SUM(net_sales) OVER (), 2) AS revenue_share_pct
FROM cat_sales
ORDER BY net_sales DESC;

-- Query 4: Top 10 Best-Selling Products by Revenue
SELECT
    p.product_id,
    p.sku,
    p.product_name,
    c.category_name,
    SUM(od.quantity) AS total_units_sold,
    ROUND(SUM(od.line_total), 2) AS total_revenue,
    i.qty_on_hand AS remaining_stock
FROM ORDER_DETAILS od
JOIN ORDERS o ON od.order_id = o.order_id
JOIN PRODUCT p ON od.product_id = p.product_id
JOIN CATEGORY c ON p.category_id = c.category_id
JOIN INVENTORY i ON p.product_id = i.product_id
WHERE o.order_status <> 'Cancelled'
GROUP BY p.product_id, p.sku, p.product_name, c.category_name, i.qty_on_hand
ORDER BY total_revenue DESC
LIMIT 10;

-- Query 5: Low-Stock Reorder Alert Report (from v_low_stock_alerts)
SELECT * FROM v_low_stock_alerts;

-- Query 6: Customer Lifetime Value & Loyalty Tier Ranking
SELECT
    customer_id,
    full_name,
    city,
    loyalty_tier,
    completed_orders,
    total_spent,
    avg_order_value,
    RANK() OVER (ORDER BY total_spent DESC) AS spend_rank
FROM v_customer_lifetime_value
ORDER BY total_spent DESC
LIMIT 10;

-- Query 7: Payment Method Distribution & Settlement Success Analysis
SELECT
    payment_method,
    payment_status,
    COUNT(*) AS txn_count,
    ROUND(SUM(amount_paid), 2) AS total_amount,
    ROUND(AVG(amount_paid), 2) AS avg_ticket_size
FROM PAYMENT
GROUP BY payment_method, payment_status
ORDER BY total_amount DESC;

-- Query 8: Supplier Fulfillment & Revenue Contribution Report
SELECT
    s.supplier_id,
    s.supplier_name,
    s.city,
    s.rating,
    COUNT(DISTINCT p.product_id) AS supplied_skus,
    COALESCE(SUM(od.quantity), 0) AS units_sold,
    COALESCE(ROUND(SUM(od.line_total), 2), 0.00) AS supplier_revenue
FROM SUPPLIER s
LEFT JOIN PRODUCT p ON s.supplier_id = p.supplier_id
LEFT JOIN ORDER_DETAILS od ON p.product_id = od.product_id
LEFT JOIN ORDERS o ON od.order_id = o.order_id AND o.order_status <> 'Cancelled'
GROUP BY s.supplier_id, s.supplier_name, s.city, s.rating
ORDER BY supplier_revenue DESC;

-- Query 9: Stored Procedure ACID Transaction Demo (Place Order + Deduct Stock)
SELECT product_id, qty_on_hand AS stock_before_order FROM INVENTORY WHERE product_id = 6;
CALL sp_place_order(1, 6, 2, 'UPI', @new_order_id, @order_msg);
SELECT @new_order_id AS created_order_id, @order_msg AS status_message;
SELECT product_id, qty_on_hand AS stock_after_order FROM INVENTORY WHERE product_id = 6;
SELECT o.order_id, o.order_number, o.total_amount, p.payment_method, p.payment_status, p.transaction_ref
FROM ORDERS o JOIN PAYMENT p ON o.order_id = p.order_id
WHERE o.order_id = @new_order_id;
