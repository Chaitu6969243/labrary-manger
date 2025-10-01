-- Create the database
CREATE DATABASE IF NOT EXISTS versewell;
USE versewell;

-- Create the books table
-- Added 'added_by' column to track the admin who added the book
CREATE TABLE IF NOT EXISTS books (
bid VARCHAR(255) PRIMARY KEY,
title VARCHAR(255) NOT NULL,
author VARCHAR(255) NOT NULL,
status ENUM('available', 'issued') DEFAULT 'available',
added_by VARCHAR(255) NOT NULL -- Admin username who added the book
);

-- Create the books_issued table (Active Loans)
CREATE TABLE IF NOT EXISTS books_issued (
issue_id INT AUTO_INCREMENT PRIMARY KEY,
bid VARCHAR(255) NOT NULL,
issuedto VARCHAR(255) NOT NULL,
issued_date DATETIME NOT NULL,
FOREIGN KEY (bid) REFERENCES books(bid) ON DELETE CASCADE
);

-- Create the store_value table (History of all issue/returns)
-- Added 'returned_by' column to track the admin who returned the book
CREATE TABLE IF NOT EXISTS store_value (
transaction_id INT AUTO_INCREMENT PRIMARY KEY,
bid VARCHAR(255) NOT NULL,
issuedto VARCHAR(255) NOT NULL,
issued_date DATETIME NOT NULL,
return_date DATETIME NULL,
returned_by VARCHAR(255) NULL, -- New column to track the admin username who processed the return
FOREIGN KEY (bid) REFERENCES books(bid) ON DELETE CASCADE
);

-- Create the admin table
CREATE TABLE IF NOT EXISTS admin (
admin_id INT AUTO_INCREMENT PRIMARY KEY,
username VARCHAR(255) NOT NULL UNIQUE,
password VARCHAR(255) NOT NULL, -- Note: In a real-world app, store password hashes (e.g., using bcrypt)
admin_type ENUM('super', 'standard') DEFAULT 'standard'
);

-- Insert default admin users
INSERT INTO admin (username, password, admin_type)
VALUES
('chaitanya', 'admin123', 'super'),
('vaishnavi', 'admin456', 'super')
ON DUPLICATE KEY UPDATE username = username;
select * from admin;

-- Create indexes
CREATE INDEX idx_books_status ON books(status);
CREATE INDEX idx_books_added_by ON books(added_by);
CREATE INDEX idx_books_issued_bid ON books_issued(bid);
CREATE INDEX idx_store_value_bid ON store_value(bid);
CREATE INDEX idx_store_value_return_date ON store_value(return_date);
CREATE INDEX idx_store_value_returned_by ON store_value(returned_by);
CREATE INDEX idx_admin_username ON admin(username);

