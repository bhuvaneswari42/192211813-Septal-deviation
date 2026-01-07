"""
SQL script to create MySQL database and tables for MySeptalDeviation

Run this in phpMyAdmin or MySQL command line after XAMPP MySQL is started
"""

-- Create database
CREATE DATABASE IF NOT EXISTS septal_deviation CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE septal_deviation;

-- Users table
CREATE TABLE IF NOT EXISTS user (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    profile_picture_url VARCHAR(512) DEFAULT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Scans table
CREATE TABLE IF NOT EXISTS scan (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    patient_name VARCHAR(255) NOT NULL,
    doctor_name VARCHAR(255) NOT NULL,
    upload_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    image_path VARCHAR(512) NOT NULL,
    FOREIGN KEY (user_id) REFERENCES user(id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Analysis Results table
CREATE TABLE IF NOT EXISTS analysisresult (
    id INT AUTO_INCREMENT PRIMARY KEY,
    scan_id INT NOT NULL,
    condition_detected VARCHAR(255) NOT NULL,
    confidence_score FLOAT NOT NULL,
    bounding_box_json TEXT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (scan_id) REFERENCES scan(id) ON DELETE CASCADE,
    INDEX idx_scan_id (scan_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Show tables created
SHOW TABLES;
