CREATE DATABASE IF NOT EXISTS shopify_insights;
USE shopify_insights;

CREATE TABLE IF NOT EXISTS store_data (
    id INT AUTO_INCREMENT PRIMARY KEY,
    website_url VARCHAR(500) NOT NULL,
    product_catalog JSON,
    hero_products JSON,
    privacy_policy TEXT,
    return_refund_policies TEXT,
    faqs JSON,
    social_handles JSON,
    contact_details JSON,
    brand_context TEXT,
    important_links JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_website_url (website_url),
    INDEX idx_created_at (created_at)
);

CREATE TABLE IF NOT EXISTS competitor_data (
    id INT AUTO_INCREMENT PRIMARY KEY,
    main_store_id INT,
    competitor_url VARCHAR(500) NOT NULL,
    competitor_name VARCHAR(200),
    product_catalog JSON,
    hero_products JSON,
    social_handles JSON,
    contact_details JSON,
    brand_context TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_main_store_id (main_store_id),
    INDEX idx_competitor_url (competitor_url),
    FOREIGN KEY (main_store_id) REFERENCES store_data(id) ON DELETE CASCADE
);
