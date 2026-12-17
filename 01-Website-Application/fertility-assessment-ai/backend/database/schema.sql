-- Production MySQL Schema for Fertility Assessment AI
-- Equivalent schema is initialized automatically for SQLite/MySQL by backend/database/db.py

CREATE DATABASE IF NOT EXISTS fertility_assessment_ai;
USE fertility_assessment_ai;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    full_name VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL DEFAULT 'clinician',
    password_hash VARCHAR(512) NOT NULL,
    consent_accepted BOOLEAN NOT NULL DEFAULT FALSE,
    consent_timestamp DATETIME NULL,
    retention_days INT NOT NULL DEFAULT 90,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS patients (
    id INT AUTO_INCREMENT PRIMARY KEY,
    owner_user_id INT NOT NULL,
    patient_code VARCHAR(64) NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    age INT NULL,
    sex_profile VARCHAR(32) NOT NULL DEFAULT 'couple',
    clinical_data_json LONGTEXT NOT NULL,
    consent_given BOOLEAN NOT NULL DEFAULT TRUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (owner_user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS assessments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    owner_user_id INT NOT NULL,
    assessment_type VARCHAR(32) NOT NULL, -- 'female', 'male', 'couple'
    input_payload_json LONGTEXT NOT NULL,
    female_result_json LONGTEXT NULL,
    male_result_json LONGTEXT NULL,
    couple_result_json LONGTEXT NULL,
    rf_score FLOAT NULL,
    secondary_score FLOAT NULL,
    secondary_model_name VARCHAR(120) NULL,
    cnn_score FLOAT NULL,
    fused_score FLOAT NOT NULL,
    risk_category VARCHAR(64) NOT NULL,
    uncertainty_json TEXT NULL,
    shap_json LONGTEXT NULL,
    lime_json LONGTEXT NULL,
    image_path VARCHAR(500) NULL,
    image_type VARCHAR(32) NULL,
    image_analysis_json TEXT NULL,
    gradcam_path VARCHAR(500) NULL,
    report_path VARCHAR(500) NULL,
    is_prototype_synthetic BOOLEAN NOT NULL DEFAULT TRUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
    FOREIGN KEY (owner_user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS audit_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NULL,
    action VARCHAR(120) NOT NULL,
    resource_type VARCHAR(64) NOT NULL,
    resource_id INT NULL,
    details VARCHAR(500) NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
