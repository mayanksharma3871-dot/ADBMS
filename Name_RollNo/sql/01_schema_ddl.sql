-- ============================================================================
-- CartNova: Online Shopping Management System (ADBMS Capstone Project)
-- File: 01_schema_ddl.sql
-- Engine: MySQL 8.0 (InnoDB, utf8mb4)
-- Tables: CATEGORY, SUPPLIER, CUSTOMER, PRODUCT, INVENTORY,
--         ORDERS, ORDER_DETAILS, PAYMENT
-- Features: 3NF Relational Schema, Self-Referencing FK, Check Constraints,
--           Views, Triggers, and ACID Stored Procedure
-- ============================================================================

DROP DATABASE IF EXISTS online_shopping_db;
CREATE DATABASE online_shopping_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;
USE online_shopping_db;

-- 1. CATEGORY (Hierarchical categories with GST/tax slab)
CREATE TABLE CATEGORY (
    category_id        INT AUTO_INCREMENT PRIMARY KEY,
    category_name      VARCHAR(80) NOT NULL UNIQUE,
    parent_category_id INT NULL,
    description        VARCHAR(255) NOT NULL,
    tax_rate_pct       DECIMAL(5,2) NOT NULL DEFAULT 18.00,
    created_at         TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_category_parent
        FOREIGN KEY (parent_category_id) REFERENCES CATEGORY(category_id)
        ON DELETE SET NULL ON UPDATE CASCADE,
    CONSTRAINT chk_category_tax CHECK (tax_rate_pct >= 0 AND tax_rate_pct <= 28.00)
) ENGINE=InnoDB;

-- 2. SUPPLIER (Vendor & wholesale partners)
CREATE TABLE SUPPLIER (
    supplier_id    INT AUTO_INCREMENT PRIMARY KEY,
    supplier_name  VARCHAR(120) NOT NULL,
    contact_person VARCHAR(100) NOT NULL,
    email          VARCHAR(120) NOT NULL UNIQUE,
    phone          VARCHAR(20) NOT NULL,
    city           VARCHAR(60) NOT NULL,
    country        VARCHAR(60) NOT NULL DEFAULT 'India',
    rating         DECIMAL(3,2) NOT NULL DEFAULT 4.50,
    created_at     TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_supplier_rating CHECK (rating >= 1.00 AND rating <= 5.00)
) ENGINE=InnoDB;

-- 3. CUSTOMER (Registered shoppers & loyalty profile)
CREATE TABLE CUSTOMER (
    customer_id      INT AUTO_INCREMENT PRIMARY KEY,
    full_name        VARCHAR(120) NOT NULL,
    email            VARCHAR(140) NOT NULL UNIQUE,
    phone            VARCHAR(20) NOT NULL,
    city             VARCHAR(60) NOT NULL,
    state            VARCHAR(60) NOT NULL,
    shipping_address VARCHAR(255) NOT NULL,
    loyalty_tier     ENUM('Bronze', 'Silver', 'Gold', 'Platinum') NOT NULL DEFAULT 'Bronze',
    reward_points    INT NOT NULL DEFAULT 0,
    registered_at    DATE NOT NULL,
    is_active        BOOLEAN NOT NULL DEFAULT TRUE,
    CONSTRAINT chk_customer_points CHECK (reward_points >= 0)
) ENGINE=InnoDB;

-- 4. PRODUCT (Core catalog linked to Category, Supplier & MongoDB product_specs)
CREATE TABLE PRODUCT (
    product_id    INT AUTO_INCREMENT PRIMARY KEY,
    sku           VARCHAR(32) NOT NULL UNIQUE,
    product_name  VARCHAR(160) NOT NULL,
    category_id   INT NOT NULL,
    supplier_id   INT NOT NULL,
    brand         VARCHAR(80) NOT NULL,
    unit_price    DECIMAL(10,2) NOT NULL,
    cost_price    DECIMAL(10,2) NOT NULL,
    discount_pct  DECIMAL(5,2) NOT NULL DEFAULT 0.00,
    mongo_spec_id VARCHAR(64) NOT NULL,
    is_active     BOOLEAN NOT NULL DEFAULT TRUE,
    created_at    TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_product_category
        FOREIGN KEY (category_id) REFERENCES CATEGORY(category_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_product_supplier
        FOREIGN KEY (supplier_id) REFERENCES SUPPLIER(supplier_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT chk_product_prices CHECK (unit_price > 0 AND cost_price > 0),
    CONSTRAINT chk_product_discount CHECK (discount_pct >= 0 AND discount_pct <= 80.00)
) ENGINE=InnoDB;

-- 5. INVENTORY (1:1 Warehouse stock control for each product)
CREATE TABLE INVENTORY (
    inventory_id      INT AUTO_INCREMENT PRIMARY KEY,
    product_id        INT NOT NULL UNIQUE,
    warehouse_code    VARCHAR(20) NOT NULL DEFAULT 'WH-BLR-01',
    qty_on_hand       INT NOT NULL DEFAULT 0,
    qty_reserved      INT NOT NULL DEFAULT 0,
    reorder_level     INT NOT NULL DEFAULT 15,
    last_restocked_at DATE NOT NULL,
    updated_at        TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_inventory_product
        FOREIGN KEY (product_id) REFERENCES PRODUCT(product_id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT chk_inv_qty CHECK (qty_on_hand >= 0 AND qty_reserved >= 0),
    CONSTRAINT chk_inv_reorder CHECK (reorder_level >= 0)
) ENGINE=InnoDB;

-- 6. ORDERS (Customer order headers)
CREATE TABLE ORDERS (
    order_id        INT AUTO_INCREMENT PRIMARY KEY,
    order_number    VARCHAR(32) NOT NULL UNIQUE,
    customer_id     INT NOT NULL,
    order_date      DATETIME NOT NULL,
    order_status    ENUM('Pending', 'Confirmed', 'Shipped', 'Delivered', 'Cancelled') NOT NULL DEFAULT 'Pending',
    shipping_city   VARCHAR(60) NOT NULL,
    subtotal_amount DECIMAL(12,2) NOT NULL DEFAULT 0.00,
    tax_amount      DECIMAL(12,2) NOT NULL DEFAULT 0.00,
    shipping_fee    DECIMAL(8,2) NOT NULL DEFAULT 0.00,
    total_amount    DECIMAL(12,2) NOT NULL DEFAULT 0.00,
    CONSTRAINT fk_orders_customer
        FOREIGN KEY (customer_id) REFERENCES CUSTOMER(customer_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT chk_order_amounts CHECK (
        subtotal_amount >= 0 AND tax_amount >= 0 AND shipping_fee >= 0 AND total_amount >= 0
    )
) ENGINE=InnoDB;

-- 7. ORDER_DETAILS (Line items linking ORDERS and PRODUCT)
CREATE TABLE ORDER_DETAILS (
    order_detail_id INT AUTO_INCREMENT PRIMARY KEY,
    order_id        INT NOT NULL,
    product_id      INT NOT NULL,
    quantity        INT NOT NULL,
    unit_price      DECIMAL(10,2) NOT NULL,
    discount_amount DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    line_total      DECIMAL(12,2) NOT NULL,
    CONSTRAINT fk_od_order
        FOREIGN KEY (order_id) REFERENCES ORDERS(order_id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_od_product
        FOREIGN KEY (product_id) REFERENCES PRODUCT(product_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT uq_order_product UNIQUE (order_id, product_id),
    CONSTRAINT chk_od_qty CHECK (quantity > 0),
    CONSTRAINT chk_od_amounts CHECK (unit_price > 0 AND discount_amount >= 0 AND line_total >= 0)
) ENGINE=InnoDB;

-- 8. PAYMENT (Payment settlement & gateway tracking)
CREATE TABLE PAYMENT (
    payment_id      INT AUTO_INCREMENT PRIMARY KEY,
    order_id        INT NOT NULL,
    payment_date    DATETIME NOT NULL,
    payment_method  ENUM('UPI', 'Credit Card', 'Debit Card', 'Net Banking', 'Wallet', 'COD') NOT NULL,
    payment_status  ENUM('Pending', 'Success', 'Failed', 'Refunded') NOT NULL DEFAULT 'Pending',
    transaction_ref VARCHAR(64) NOT NULL UNIQUE,
    amount_paid     DECIMAL(12,2) NOT NULL,
    CONSTRAINT fk_payment_order
        FOREIGN KEY (order_id) REFERENCES ORDERS(order_id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT chk_payment_amount CHECK (amount_paid >= 0)
) ENGINE=InnoDB;

-- ============================================================================
-- REPORTING VIEWS
-- ============================================================================

CREATE OR REPLACE VIEW v_product_catalog_stock AS
SELECT
    p.product_id,
    p.sku,
    p.product_name,
    p.brand,
    c.category_name,
    COALESCE(pc.category_name, c.category_name) AS root_category,
    s.supplier_name,
    p.unit_price,
    p.discount_pct,
    ROUND(p.unit_price * (1 - p.discount_pct / 100), 2) AS effective_price,
    c.tax_rate_pct,
    i.warehouse_code,
    i.qty_on_hand,
    i.reorder_level,
    CASE
        WHEN i.qty_on_hand = 0 THEN 'OUT_OF_STOCK'
        WHEN i.qty_on_hand <= i.reorder_level THEN 'LOW_STOCK'
        ELSE 'IN_STOCK'
    END AS stock_status,
    p.mongo_spec_id
FROM PRODUCT p
JOIN CATEGORY c ON p.category_id = c.category_id
LEFT JOIN CATEGORY pc ON c.parent_category_id = pc.category_id
JOIN SUPPLIER s ON p.supplier_id = s.supplier_id
JOIN INVENTORY i ON p.product_id = i.product_id;

CREATE OR REPLACE VIEW v_low_stock_alerts AS
SELECT
    p.product_id,
    p.sku,
    p.product_name,
    c.category_name,
    s.supplier_name,
    s.email AS supplier_email,
    i.warehouse_code,
    i.qty_on_hand,
    i.reorder_level,
    (i.reorder_level * 2 - i.qty_on_hand) AS suggested_reorder_qty
FROM INVENTORY i
JOIN PRODUCT p ON i.product_id = p.product_id
JOIN CATEGORY c ON p.category_id = c.category_id
JOIN SUPPLIER s ON p.supplier_id = s.supplier_id
WHERE i.qty_on_hand <= i.reorder_level
ORDER BY i.qty_on_hand ASC;

CREATE OR REPLACE VIEW v_monthly_sales_summary AS
SELECT
    DATE_FORMAT(o.order_date, '%Y-%m') AS sales_month,
    COUNT(DISTINCT o.order_id) AS total_orders,
    COUNT(DISTINCT o.customer_id) AS unique_customers,
    SUM(od.quantity) AS total_units_sold,
    ROUND(SUM(o.subtotal_amount), 2) AS gross_subtotal,
    ROUND(SUM(o.tax_amount), 2) AS total_tax,
    ROUND(SUM(o.total_amount), 2) AS net_revenue,
    ROUND(AVG(o.total_amount), 2) AS avg_order_value
FROM ORDERS o
JOIN (
    SELECT order_id, SUM(quantity) AS quantity
    FROM ORDER_DETAILS
    GROUP BY order_id
) od ON o.order_id = od.order_id
WHERE o.order_status <> 'Cancelled'
GROUP BY DATE_FORMAT(o.order_date, '%Y-%m')
ORDER BY sales_month ASC;

CREATE OR REPLACE VIEW v_customer_lifetime_value AS
SELECT
    c.customer_id,
    c.full_name,
    c.city,
    c.loyalty_tier,
    c.reward_points,
    COUNT(o.order_id) AS completed_orders,
    COALESCE(ROUND(SUM(o.total_amount), 2), 0.00) AS total_spent,
    COALESCE(ROUND(AVG(o.total_amount), 2), 0.00) AS avg_order_value,
    MAX(o.order_date) AS last_order_date
FROM CUSTOMER c
LEFT JOIN ORDERS o
    ON c.customer_id = o.customer_id
    AND o.order_status <> 'Cancelled'
GROUP BY c.customer_id, c.full_name, c.city, c.loyalty_tier, c.reward_points;

-- ============================================================================
-- TRIGGERS (Automated Stock Validation, Deduction & Cancellation Restock)
-- ============================================================================
DELIMITER //

CREATE TRIGGER trg_before_order_detail_insert
BEFORE INSERT ON ORDER_DETAILS
FOR EACH ROW
BEGIN
    DECLARE v_available INT;
    SELECT qty_on_hand INTO v_available
    FROM INVENTORY
    WHERE product_id = NEW.product_id;

    IF v_available IS NULL THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Inventory record not found for product.';
    END IF;

    IF v_available < NEW.quantity THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Insufficient stock in INVENTORY for requested quantity.';
    END IF;
END//

CREATE TRIGGER trg_after_order_detail_insert
AFTER INSERT ON ORDER_DETAILS
FOR EACH ROW
BEGIN
    UPDATE INVENTORY
    SET qty_on_hand = qty_on_hand - NEW.quantity
    WHERE product_id = NEW.product_id;
END//

CREATE TRIGGER trg_after_order_cancel_restore
AFTER UPDATE ON ORDERS
FOR EACH ROW
BEGIN
    IF OLD.order_status <> 'Cancelled' AND NEW.order_status = 'Cancelled' THEN
        UPDATE INVENTORY i
        JOIN ORDER_DETAILS od ON i.product_id = od.product_id
        SET i.qty_on_hand = i.qty_on_hand + od.quantity
        WHERE od.order_id = NEW.order_id;

        UPDATE PAYMENT
        SET payment_status = 'Refunded'
        WHERE order_id = NEW.order_id AND payment_status = 'Success';
    END IF;
END//

-- ============================================================================
-- STORED PROCEDURE: ACID Transactional Single-Item Order Placement
-- ============================================================================
CREATE PROCEDURE sp_place_order(
    IN  p_customer_id    INT,
    IN  p_product_id     INT,
    IN  p_quantity       INT,
    IN  p_payment_method VARCHAR(30),
    OUT p_order_id       INT,
    OUT p_status_msg     VARCHAR(200)
)
BEGIN
    DECLARE v_stock INT DEFAULT 0;
    DECLARE v_unit_price DECIMAL(10,2);
    DECLARE v_discount_pct DECIMAL(5,2);
    DECLARE v_tax_pct DECIMAL(5,2);
    DECLARE v_city VARCHAR(60);
    DECLARE v_disc_amt DECIMAL(10,2);
    DECLARE v_line_total DECIMAL(12,2);
    DECLARE v_tax_amt DECIMAL(12,2);
    DECLARE v_ship_fee DECIMAL(8,2);
    DECLARE v_grand_total DECIMAL(12,2);
    DECLARE v_order_num VARCHAR(32);
    DECLARE v_txn_ref VARCHAR(64);

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_order_id = -1;
        SET p_status_msg = 'Transaction rolled back due to stock or constraint violation.';
    END;

    IF p_quantity <= 0 THEN
        SET p_order_id = -1;
        SET p_status_msg = 'Invalid quantity: must be greater than zero.';
    ELSE
        START TRANSACTION;

        SELECT i.qty_on_hand
        INTO v_stock
        FROM INVENTORY i
        WHERE i.product_id = p_product_id
        FOR UPDATE;

        IF v_stock < p_quantity THEN
            ROLLBACK;
            SET p_order_id = -1;
            SET p_status_msg = CONCAT('Insufficient stock. Available: ', v_stock);
        ELSE
            SELECT p.unit_price, p.discount_pct, c.tax_rate_pct
            INTO v_unit_price, v_discount_pct, v_tax_pct
            FROM PRODUCT p
            JOIN CATEGORY c ON p.category_id = c.category_id
            WHERE p.product_id = p_product_id;

            SELECT city INTO v_city FROM CUSTOMER WHERE customer_id = p_customer_id;

            SET v_disc_amt = ROUND((v_unit_price * p_quantity) * (v_discount_pct / 100.0), 2);
            SET v_line_total = ROUND((v_unit_price * p_quantity) - v_disc_amt, 2);
            SET v_tax_amt = ROUND(v_line_total * (v_tax_pct / 100.0), 2);
            SET v_ship_fee = IF(v_line_total >= 1500.00, 0.00, 79.00);
            SET v_grand_total = v_line_total + v_tax_amt + v_ship_fee;
            SET v_order_num = CONCAT('ORD-', DATE_FORMAT(NOW(), '%Y%m%d'), '-', LPAD(FLOOR(1000 + RAND() * 8999), 4, '0'));
            SET v_txn_ref = CONCAT('TXN-', UPPER(SUBSTRING(MD5(UUID()), 1, 12)));

            INSERT INTO ORDERS (
                order_number, customer_id, order_date, order_status,
                shipping_city, subtotal_amount, tax_amount, shipping_fee, total_amount
            ) VALUES (
                v_order_num, p_customer_id, NOW(), 'Confirmed',
                v_city, v_line_total, v_tax_amt, v_ship_fee, v_grand_total
            );

            SET p_order_id = LAST_INSERT_ID();

            INSERT INTO ORDER_DETAILS (
                order_id, product_id, quantity, unit_price, discount_amount, line_total
            ) VALUES (
                p_order_id, p_product_id, p_quantity, v_unit_price, v_disc_amt, v_line_total
            );

            INSERT INTO PAYMENT (
                order_id, payment_date, payment_method, payment_status, transaction_ref, amount_paid
            ) VALUES (
                p_order_id, NOW(), p_payment_method, 'Success', v_txn_ref, v_grand_total
            );

            UPDATE CUSTOMER
            SET reward_points = reward_points + FLOOR(v_grand_total / 100)
            WHERE customer_id = p_customer_id;

            COMMIT;
            SET p_status_msg = CONCAT('Order ', v_order_num, ' placed successfully.');
        END IF;
    END IF;
END//

DELIMITER ;
