CREATE DATABASE IF NOT EXISTS emotion_analyzer
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE emotion_analyzer;

CREATE TABLE IF NOT EXISTS analysis_history (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    source_text TEXT NOT NULL,
    target_language VARCHAR(16) NOT NULL,
    translated_text TEXT NOT NULL,
    emotion VARCHAR(32) NOT NULL,
    confidence DECIMAL(7,6) NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    INDEX idx_analysis_created_at (created_at),
    INDEX idx_analysis_emotion (emotion)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
