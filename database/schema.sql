CREATE TABLE IF NOT EXISTS reports (
    id VARCHAR(40) PRIMARY KEY,
    reporter_name VARCHAR(80) NULL,
    category VARCHAR(40) NOT NULL,
    sender VARCHAR(160) NULL,
    suspicious_url VARCHAR(2048) NULL,
    message_content TEXT NOT NULL,
    extra_details TEXT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'Pending',
    severity VARCHAR(10) NOT NULL DEFAULT 'Medium',
    published_at DATETIME(6) NULL,
    tracking_token_hash CHAR(64) NULL,
    created_at DATETIME(6) NOT NULL,
    INDEX idx_reports_status_published (status, published_at),
    INDEX idx_reports_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
