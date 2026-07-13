-- =============================================
-- LIKE AN ECHO CAFÉ - Database Schema
-- Class XII Computer Science Project
-- =============================================

-- WARNING: This will DELETE your existing database!
-- Comment out the next line if you want to keep existing data
-- DROP DATABASE IF EXISTS like_an_echo_cafe;

-- Create database
CREATE DATABASE IF NOT EXISTS like_an_echo_cafe;
USE like_an_echo_cafe;

-- =============================================
-- 1. MENU TABLE
-- Stores all food and beverage items
-- =============================================
CREATE TABLE IF NOT EXISTS menu (
    item_id INT AUTO_INCREMENT PRIMARY KEY,
    item_name VARCHAR(100) NOT NULL,
    category VARCHAR(50),
    price DECIMAL(10,2) NOT NULL CHECK (price >= 0),
    availability BOOLEAN DEFAULT TRUE
);

-- Sample menu items
INSERT INTO menu (item_name, category, price, availability) VALUES
('Cappuccino', 'Coffee', 120.00, TRUE),
('Espresso', 'Coffee', 90.00, TRUE),
('Latte', 'Coffee', 130.00, TRUE),
('Mocha', 'Coffee', 140.00, TRUE),
('Americano', 'Coffee', 100.00, TRUE),
('Sandwich', 'Snack', 150.00, TRUE),
('Muffin', 'Dessert', 70.00, TRUE),
('Croissant', 'Dessert', 85.00, TRUE),
('Brownie', 'Dessert', 95.00, TRUE),
('Green Tea', 'Beverage', 95.00, TRUE),
('Hot Chocolate', 'Beverage', 110.00, TRUE),
('Fresh Juice', 'Beverage', 120.00, TRUE);

-- =============================================
-- 2. CUSTOMERS TABLE
-- Stores customer information and loyalty points
-- =============================================
CREATE TABLE IF NOT EXISTS customers (
    customer_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    phone VARCHAR(15),
    email VARCHAR(100),
    loyalty_points INT DEFAULT 0,
    feedback TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Sample customers
INSERT INTO customers (name, phone, email, loyalty_points) VALUES
('Rahul Sharma', '9876543210', 'rahul@example.com', 10),
('Sneha Patel', '9123456780', 'sneha@example.com', 5),
('Amit Kumar', '9988776655', 'amit@example.com', 0),
('Priya Singh', '9876543211', 'priya@example.com', 8),
('Vikram Reddy', '9876543212', 'vikram@example.com', 3);

-- =============================================
-- 3. STAFF TABLE
-- Stores employee information
-- =============================================
CREATE TABLE IF NOT EXISTS staff (
    staff_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    role VARCHAR(50),
    attendance INT DEFAULT 0,
    salary DECIMAL(10,2),
    hire_date DATE,
    status VARCHAR(20) DEFAULT 'Active'
);

-- Sample staff
INSERT INTO staff (name, role, salary, hire_date) VALUES
('Ramesh Kumar', 'Barista', 15000.00, '2024-01-15'),
('Anjali Mehta', 'Cashier', 12000.00, '2024-02-01'),
('Priya Singh', 'Manager', 25000.00, '2023-12-01'),
('Sanjay Patel', 'Server', 10000.00, '2024-03-01');

-- =============================================
-- 4. INVENTORY TABLE
-- Tracks stock levels
-- =============================================
CREATE TABLE IF NOT EXISTS inventory (
    item_id INT AUTO_INCREMENT PRIMARY KEY,
    item_name VARCHAR(100) NOT NULL,
    quantity INT DEFAULT 0 CHECK (quantity >= 0),
    min_quantity INT DEFAULT 5,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Sample inventory
INSERT INTO inventory (item_name, quantity, min_quantity) VALUES
('Coffee Beans (kg)', 20, 5),
('Milk (litres)', 15, 5),
('Sugar (kg)', 10, 3),
('Muffins (pcs)', 30, 10),
('Bread (loaves)', 12, 5),
('Cream (litres)', 8, 3),
('Tea Leaves (kg)', 5, 2),
('Chocolate Syrup (litres)', 7, 3);

-- =============================================
-- 5. ORDERS TABLE
-- Main order records
-- =============================================
CREATE TABLE IF NOT EXISTS orders (
    order_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT,
    order_type VARCHAR(20) CHECK (order_type IN ('Dine-In', 'Takeaway', 'Online')),
    total_amount DECIMAL(10,2) DEFAULT 0,
    status VARCHAR(20) DEFAULT 'Pending' CHECK (status IN ('Pending', 'Completed', 'Cancelled')),
    order_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE SET NULL
);

-- =============================================
-- 6. ORDER ITEMS TABLE
-- Individual items in each order
-- =============================================
CREATE TABLE IF NOT EXISTS order_items (
    order_item_id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    item_id INT NOT NULL,
    quantity INT NOT NULL CHECK (quantity > 0),
    subtotal DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE,
    FOREIGN KEY (item_id) REFERENCES menu(item_id)
);

-- =============================================
-- 7. RESERVATIONS TABLE
-- Table bookings
-- =============================================
CREATE TABLE IF NOT EXISTS reservations (
    reservation_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT,
    table_no INT NOT NULL,
    reservation_time DATETIME NOT NULL,
    status VARCHAR(20) DEFAULT 'Booked' CHECK (status IN ('Booked', 'Completed', 'Cancelled')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE SET NULL
);

-- Sample reservation
INSERT INTO reservations (customer_id, table_no, reservation_time, status) VALUES
(2, 5, '2026-07-20 19:00:00', 'Booked');

-- =============================================
-- 8. TRIGGER: Update inventory when order is placed
-- (Auto reduces inventory when items are ordered)
-- =============================================
DELIMITER //
CREATE TRIGGER update_inventory_on_order
AFTER INSERT ON order_items
FOR EACH ROW
BEGIN
    -- This would update inventory if we had item mappings
    -- For now, we'll keep it simple
    -- UPDATE inventory SET quantity = quantity - NEW.quantity 
    -- WHERE item_name = (SELECT item_name FROM menu WHERE item_id = NEW.item_id);
END//
DELIMITER ;

-- =============================================
-- 9. VIEWS FOR REPORTS
-- =============================================

-- View: Daily sales summary
CREATE OR REPLACE VIEW daily_sales AS
SELECT 
    DATE(order_time) as sale_date,
    COUNT(*) as total_orders,
    SUM(total_amount) as total_revenue,
    AVG(total_amount) as average_order_value
FROM orders 
WHERE status = 'Completed'
GROUP BY DATE(order_time);

-- View: Customer loyalty ranking
CREATE OR REPLACE VIEW customer_loyalty AS
SELECT 
    customer_id,
    name,
    phone,
    loyalty_points,
    RANK() OVER (ORDER BY loyalty_points DESC) as loyalty_rank
FROM customers
WHERE loyalty_points > 0;

-- =============================================
-- 10. SAMPLE QUERIES FOR TESTING
-- =============================================

-- View all data
SELECT '=== MENU ===' as '';
SELECT * FROM menu;

SELECT '=== CUSTOMERS ===' as '';
SELECT * FROM customers;

SELECT '=== STAFF ===' as '';
SELECT * FROM staff;

SELECT '=== INVENTORY ===' as '';
SELECT * FROM inventory;

SELECT '=== RESERVATIONS ===' as '';
SELECT * FROM reservations;

SELECT '=== DAILY SALES VIEW ===' as '';
SELECT * FROM daily_sales;

SELECT '=== CUSTOMER LOYALTY RANKING ===' as '';
SELECT * FROM customer_loyalty;

-- =============================================
-- END OF SCHEMA
-- =============================================