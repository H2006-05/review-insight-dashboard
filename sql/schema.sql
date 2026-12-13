CREATE DATABASE IF NOT EXISTS review_nlp
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE review_nlp;

CREATE TABLE IF NOT EXISTS analysis_batches (
  id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  title VARCHAR(120) NOT NULL,
  total_count INT NOT NULL DEFAULT 0,
  positive_count INT NOT NULL DEFAULT 0,
  negative_count INT NOT NULL DEFAULT 0,
  neutral_count INT NOT NULL DEFAULT 0,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS comments (
  id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  batch_id INT NOT NULL,
  content TEXT NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_comments_batch FOREIGN KEY (batch_id)
    REFERENCES analysis_batches(id) ON DELETE CASCADE,
  INDEX ix_comments_batch_id (batch_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS analysis_results (
  id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  comment_id INT NOT NULL UNIQUE,
  sentiment_label VARCHAR(16) NOT NULL,
  sentiment_score FLOAT NOT NULL,
  keywords_json JSON NOT NULL,
  CONSTRAINT fk_results_comment FOREIGN KEY (comment_id)
    REFERENCES comments(id) ON DELETE CASCADE,
  INDEX ix_analysis_results_label (sentiment_label)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS reports (
  id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  batch_id INT NOT NULL,
  content TEXT NOT NULL,
  stats_json JSON NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_reports_batch FOREIGN KEY (batch_id)
    REFERENCES analysis_batches(id) ON DELETE CASCADE,
  INDEX ix_reports_batch_id (batch_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
