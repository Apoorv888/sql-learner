-- Banking Ledger Dataset: branches, accounts, transactions

CREATE TABLE branches (
    branch_id INTEGER PRIMARY KEY,
    branch_name VARCHAR NOT NULL,
    city VARCHAR NOT NULL
);

CREATE TABLE accounts (
    account_id INTEGER PRIMARY KEY,
    account_number VARCHAR UNIQUE NOT NULL,
    customer_name VARCHAR NOT NULL,
    branch_id INTEGER REFERENCES branches(branch_id),
    account_type VARCHAR NOT NULL, -- 'Savings', 'Checking', 'Business'
    balance DECIMAL(14, 2) NOT NULL,
    status VARCHAR NOT NULL -- 'Active', 'Frozen', 'Dormant'
);

CREATE TABLE transactions (
    transaction_id BIGINT PRIMARY KEY,
    account_id INTEGER REFERENCES accounts(account_id),
    transaction_type VARCHAR NOT NULL, -- 'Deposit', 'Withdrawal', 'Transfer_In', 'Transfer_Out'
    amount DECIMAL(12, 2) NOT NULL,
    transaction_time TIMESTAMP NOT NULL,
    description VARCHAR
);

-- Seed Data
INSERT INTO branches VALUES
(1, 'Metro Central', 'Mumbai'),
(2, 'Tech Park Branch', 'Bengaluru'),
(3, 'Connaught Place', 'Delhi');

INSERT INTO accounts VALUES
(101, 'ACC-8821', 'Ramesh Sharma', 1, 'Savings', 45000.00, 'Active'),
(102, 'ACC-9932', 'Ananya Deshmukh', 1, 'Checking', 12000.50, 'Active'),
(103, 'ACC-1104', 'Cloud Innovations LLP', 2, 'Business', 485000.00, 'Active'),
(104, 'ACC-4491', 'Siddharth Roy', 2, 'Savings', 3500.00, 'Dormant'),
(105, 'ACC-7723', 'Meera Nair', 3, 'Savings', 88000.00, 'Active');

INSERT INTO transactions VALUES
(1, 101, 'Deposit', 20000.00, '2023-09-01 10:15:00', 'Salary Credit'),
(2, 101, 'Withdrawal', 5000.00, '2023-09-05 14:20:00', 'ATM Cash'),
(3, 102, 'Deposit', 15000.00, '2023-09-02 11:00:00', 'Cheque Deposit'),
(4, 102, 'Withdrawal', 7500.00, '2023-09-04 18:30:00', 'Card Purchase'),
(5, 103, 'Deposit', 150000.00, '2023-09-03 09:30:00', 'Client Inbound Wire'),
(6, 103, 'Transfer_Out', 50000.00, '2023-09-06 16:00:00', 'Vendor Payout'),
(7, 105, 'Deposit', 30000.00, '2023-09-01 12:45:00', 'Consulting Fees'),
(8, 105, 'Withdrawal', 12000.00, '2023-09-08 19:10:00', 'Online Shopping');
