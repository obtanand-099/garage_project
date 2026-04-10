CREATE DATABASE IF NOT EXISTS garage_db;
USE garage_db;

-- 1) Customer Table
CREATE TABLE IF NOT EXISTS customer (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    phone VARCHAR(20) NOT NULL,
    address TEXT
);

-- 2) Vehicle Table
CREATE TABLE IF NOT EXISTS vehicle (
    id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT NOT NULL,
    vehicle_number VARCHAR(50) NOT NULL,
    brand VARCHAR(100) NOT NULL,
    model VARCHAR(100) NOT NULL,
    fuel_type VARCHAR(50) NOT NULL,
    year INT,
    FOREIGN KEY (customer_id) REFERENCES customer(id) ON DELETE CASCADE
);

-- 3) Invoice Table
CREATE TABLE IF NOT EXISTS invoice (
    id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT NOT NULL,
    vehicle_id INT NOT NULL,
    service_date DATE NOT NULL,
    service_type VARCHAR(255) NOT NULL,
    labour_charge DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    parts_charge DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    total_amount DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    payment_status VARCHAR(50) NOT NULL DEFAULT 'Pending',
    FOREIGN KEY (customer_id) REFERENCES customer(id) ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (vehicle_id) REFERENCES vehicle(id) ON DELETE CASCADE ON UPDATE CASCADE
);

-- 4) ResaleCar Table
CREATE TABLE IF NOT EXISTS resalecar (
    id INT AUTO_INCREMENT PRIMARY KEY,
    car_name VARCHAR(255) NOT NULL,
    registration_number VARCHAR(100) NOT NULL,
    purchase_price DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    repair_cost DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    selling_price DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    profit DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    status VARCHAR(50) NOT NULL DEFAULT 'Available'
);

-- 5) Worker Table (Login System)
CREATE TABLE IF NOT EXISTS worker (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) NOT NULL UNIQUE,
    password VARCHAR(100) NOT NULL,
    role ENUM('admin', 'worker') NOT NULL DEFAULT 'worker'
);

-- Insert sample Data
INSERT INTO customer (name, phone, address) VALUES
('John Doe', '1234567890', '123 Main St, City'),
('Jane Smith', '0987654321', '456 Oak Ave, Town');

INSERT INTO worker (username, password, role) VALUES
('admin', 'admin123', 'admin'),
('worker1', 'pass123', 'worker');

INSERT INTO vehicle (customer_id, vehicle_number, brand, model, fuel_type, year) VALUES
(1, 'AB-12C-3456', 'Toyota', 'Corolla', 'Petrol', 2018),
(2, 'XY-98Z-7654', 'Honda', 'Civic', 'Diesel', 2020);

INSERT INTO invoice (customer_id, vehicle_id, service_date, service_type, labour_charge, parts_charge, total_amount, payment_status) VALUES
(1, 1, '2023-10-01', 'General Servicing', 50.00, 150.00, 200.00, 'Paid'),
(2, 2, '2023-10-05', 'Engine Repair', 200.00, 500.00, 700.00, 'Pending');

INSERT INTO resalecar (car_name, registration_number, purchase_price, repair_cost, selling_price, profit, status) VALUES
('Ford Mustang', 'FM-1234', 15000.00, 2000.00, 20000.00, 3000.00, 'Available'),
('Chevrolet Camaro', 'CC-5678', 12000.00, 1000.00, 16000.00, 3000.00, 'Sold');
