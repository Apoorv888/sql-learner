-- E-Commerce Dataset: customers, categories, products, orders, order_items

CREATE TABLE categories (
    category_id INTEGER PRIMARY KEY,
    category_name VARCHAR NOT NULL
);

CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    name VARCHAR NOT NULL,
    email VARCHAR UNIQUE NOT NULL,
    city VARCHAR NOT NULL,
    signup_date DATE NOT NULL
);

CREATE TABLE products (
    product_id INTEGER PRIMARY KEY,
    product_name VARCHAR NOT NULL,
    category_id INTEGER REFERENCES categories(category_id),
    price DECIMAL(10, 2) NOT NULL,
    stock_quantity INTEGER NOT NULL
);

CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    customer_id INTEGER REFERENCES customers(customer_id),
    order_date DATE NOT NULL,
    status VARCHAR NOT NULL, -- 'Completed', 'Cancelled', 'Pending'
    total_amount DECIMAL(10, 2) NOT NULL
);

CREATE TABLE order_items (
    item_id INTEGER PRIMARY KEY,
    order_id INTEGER REFERENCES orders(order_id),
    product_id INTEGER REFERENCES products(product_id),
    quantity INTEGER NOT NULL,
    unit_price DECIMAL(10, 2) NOT NULL
);

-- Seed Data
INSERT INTO categories VALUES
(1, 'Electronics'),
(2, 'Footwear'),
(3, 'Apparel'),
(4, 'Home & Kitchen');

INSERT INTO customers VALUES
(1, 'Aarav Patel', 'aarav.patel@email.com', 'Mumbai', '2022-01-10'),
(2, 'Neha Gupta', 'neha.gupta@email.com', 'Delhi', '2022-03-15'),
(3, 'Rohan Verma', 'rohan.verma@email.com', 'Bengaluru', '2022-05-20'),
(4, 'Sneha Rao', 'sneha.rao@email.com', 'Hyderabad', '2022-08-01'),
(5, 'Vikram Malhotra', 'vikram.m@email.com', 'Mumbai', '2023-01-12');

INSERT INTO products VALUES
(101, 'Noise-Cancelling Headphones', 1, 149.99, 50),
(102, 'Mechanical Keyboard', 1, 89.99, 30),
(103, 'Ultra-Wide Monitor 27-inch', 1, 329.99, 15),
(104, 'Running Pro Shoes', 2, 79.99, 45),
(105, 'Classic Canvas Sneakers', 2, 45.00, 80),
(106, 'Cotton Slim-Fit Hoodie', 3, 39.99, 60),
(107, 'Aeropress Coffee Maker', 4, 35.00, 25);

INSERT INTO orders VALUES
(1001, 1, '2023-02-10', 'Completed', 239.98),
(1002, 2, '2023-02-14', 'Completed', 329.99),
(1003, 1, '2023-03-01', 'Cancelled', 79.99),
(1004, 3, '2023-03-15', 'Completed', 124.99),
(1005, 4, '2023-04-02', 'Completed', 149.99),
(1006, 2, '2023-05-18', 'Completed', 74.99),
(1007, 5, '2023-06-20', 'Pending', 89.99);

INSERT INTO order_items VALUES
(1, 1001, 101, 1, 149.99),
(2, 1001, 102, 1, 89.99),
(3, 1002, 103, 1, 329.99),
(4, 1003, 104, 1, 79.99),
(5, 1004, 104, 1, 79.99),
(6, 1004, 105, 1, 45.00),
(7, 1005, 101, 1, 149.99),
(8, 1006, 106, 1, 39.99),
(9, 1006, 107, 1, 35.00),
(10, 1007, 102, 1, 89.99);
