-- Create orders table
CREATE TABLE IF NOT EXISTS orders (
    order_id SERIAL PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    order_date TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(50) NOT NULL,
    total_amount DECIMAL(10, 2) NOT NULL,
    product_name VARCHAR(255),
    quantity INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert sample data
INSERT INTO orders (customer_id, order_date, status, total_amount, product_name, quantity) VALUES
(1, '2024-01-15 10:30:00', 'completed', 1299.99, 'Laptop Pro', 1),
(2, '2024-01-16 14:20:00', 'completed', 599.99, 'Wireless Headphones', 2),
(1, '2024-01-18 09:15:00', 'completed', 899.99, 'Smartphone X', 1),
(3, '2024-01-20 16:45:00', 'pending', 2499.99, 'Desktop Workstation', 1),
(4, '2024-01-22 11:00:00', 'completed', 149.99, 'Keyboard', 3),
(2, '2024-01-25 13:30:00', 'completed', 799.99, 'Monitor 27"', 1),
(5, '2024-01-28 15:20:00', 'shipped', 1899.99, 'Gaming Laptop', 1),
(3, '2024-02-01 10:10:00', 'completed', 299.99, 'Webcam HD', 2),
(6, '2024-02-03 14:55:00', 'completed', 499.99, 'Tablet Plus', 1),
(4, '2024-02-05 09:40:00', 'cancelled', 3499.99, 'Server Equipment', 1),
(7, '2024-02-08 12:25:00', 'completed', 189.99, 'Mouse Wireless', 5),
(5, '2024-02-10 16:15:00', 'completed', 1599.99, 'MacBook Air', 1),
(8, '2024-02-12 11:30:00', 'processing', 899.99, 'iPad Pro', 1),
(6, '2024-02-15 14:00:00', 'completed', 349.99, 'AirPods Pro', 2),
(9, '2024-02-18 10:45:00', 'completed', 2299.99, 'iMac 24"', 1),
(7, '2024-02-20 13:20:00', 'shipped', 699.99, 'Smart Watch', 1),
(10, '2024-02-22 15:55:00', 'completed', 449.99, 'Bluetooth Speaker', 3),
(8, '2024-02-25 09:30:00', 'completed', 1199.99, 'Camera DSLR', 1),
(9, '2024-02-28 12:10:00', 'completed', 799.99, 'Drone Mini', 1),
(10, '2024-03-01 14:40:00', 'pending', 2999.99, 'Home Theater System', 1);

-- Create index for better query performance
CREATE INDEX idx_orders_customer_id ON orders(customer_id);
CREATE INDEX idx_orders_status ON orders(status);
CREATE INDEX idx_orders_order_date ON orders(order_date);
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "app.py"]

