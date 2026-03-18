CREATE DATABASE IF NOT EXISTS roomkey_db CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
CREATE USER IF NOT EXISTS 'roomkey_user'@'localhost' IDENTIFIED BY 'loleris1234';
GRANT ALL PRIVILEGES ON roomkey_db.* TO 'roomkey_user'@'localhost';
FLUSH PRIVILEGES;
