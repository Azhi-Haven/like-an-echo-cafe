-- =============================================
-- LIKE AN ECHO CAFÉ - Database Schema
-- =============================================

CREATE DATABASE IF NOT EXISTS like_an_echo_cafe;
USE like_an_echo_cafe;

-- 1. MENU TABLE
CREATE TABLE IF NOT EXISTS menu (
    item_id INT AUTO_INCREMENT PRIMARY KEY,
    item_name VARCHAR(100) NOT NULL,
    category VARCHAR(50),
    price DECIMAL(10,2) NOT NULL CHECK (price >= 0),
    availability BOOLEAN DEFAULT TRUE
);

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

-- 2. CUSTOMERS TABLE
CREATE TABLE IF NOT EXISTS customers (
    customer_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    phone VARCHAR(15),
    email VARCHAR(100),
    loyalty_points INT DEFAULT 0,
    feedback TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO customers (name, phone, email, loyalty_points) VALUES
('Rahul Sharma', '9876543210', 'rahul@example.com', 10),
('Sneha Patel', '9123456780', 'sneha@example.com', 5),
('Amit Kumar', '9988776655', 'amit@example.com', 0),
('Priya Singh', '9876543211', 'priya@example.com', 8),
('Vikram Reddy', '9876543212', 'vikram@example.com', 3);

-- 3. STAFF TABLE
CREATE TABLE IF NOT EXISTS staff (
    staff_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    role VARCHAR(50),
    attendance INT DEFAULT 0,
    salary DECIMAL(10,2),
    hire_date DATE,
    status VARCHAR(20) DEFAULT 'Active'
);

INSERT INTO staff (name, role, salary, hire_date) VALUES
('Ramesh Kumar', 'Barista', 15000.00, '2024-01-15'),
('Anjali Mehta', 'Cashier', 12000.00, '2024-02-01'),
('Priya Singh', 'Manager', 25000.00, '2023-12-01'),
('Sanjay Patel', 'Server', 10000.00, '2024-03-01');

-- 4. INVENTORY TABLE
CREATE TABLE IF NOT EXISTS inventory (
    item_id INT AUTO_INCREMENT PRIMARY KEY,
    item_name VARCHAR(100) NOT NULL,
    quantity INT DEFAULT 0 CHECK (quantity >= 0),
    min_quantity INT DEFAULT 5,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

INSERT INTO inventory (item_name, quantity, min_quantity) VALUES
('Coffee Beans (kg)', 20, 5),
('Milk (litres)', 15, 5),
('Sugar (kg)', 10, 3),
('Muffins (pcs)', 30, 10),
('Bread (loaves)', 12, 5),
('Cream (litres)', 8, 3),
('Tea Leaves (kg)', 5, 2),
('Chocolate Syrup (litres)', 7, 3);

-- 5. ORDERS TABLE
CREATE TABLE IF NOT EXISTS orders (
    order_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT,
    order_type VARCHAR(20) CHECK (order_type IN ('Dine-In', 'Takeaway', 'Online')),
    total_amount DECIMAL(10,2) DEFAULT 0,
    status VARCHAR(20) DEFAULT 'Pending' CHECK (status IN ('Pending', 'Completed', 'Cancelled')),
    order_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE SET NULL
);

-- 6. ORDER ITEMS TABLE
CREATE TABLE IF NOT EXISTS order_items (
    order_item_id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    item_id INT NOT NULL,
    quantity INT NOT NULL CHECK (quantity > 0),
    subtotal DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE,
    FOREIGN KEY (item_id) REFERENCES menu(item_id)
);

-- 7. RESERVATIONS TABLE
CREATE TABLE IF NOT EXISTS reservations (
    reservation_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT,
    table_no INT NOT NULL,
    reservation_time DATETIME NOT NULL,
    status VARCHAR(20) DEFAULT 'Booked' CHECK (status IN ('Booked', 'Completed', 'Cancelled')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE SET NULL
);

INSERT INTO reservations (customer_id, table_no, reservation_time, status) VALUES
(2, 5, DATE_ADD(NOW(), INTERVAL 1 DAY), 'Booked');

-- Show all tables
SHOW TABLES;
