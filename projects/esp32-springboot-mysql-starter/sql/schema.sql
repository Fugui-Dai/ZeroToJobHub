-- 面向 MySQL 8.4 LTS（8.x 兼容）
CREATE DATABASE IF NOT EXISTS iot_demo
  CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
USE iot_demo;

-- 设备台账：token_hash 仅存 SHA-256 摘要，不存明文 Token
CREATE TABLE IF NOT EXISTS iot_device (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  device_id VARCHAR(64) NOT NULL,
  token_hash BINARY(32) NOT NULL,
  display_name VARCHAR(100) NOT NULL,
  enabled TINYINT(1) NOT NULL DEFAULT 1,
  created_at TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  PRIMARY KEY (id),
  UNIQUE KEY uk_device_id (device_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- 遥测表：uk_device_sample 保证设备重试时幂等去重，idx_device_time 加速最近 N 条查询
CREATE TABLE IF NOT EXISTS iot_telemetry (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  device_id VARCHAR(64) NOT NULL,
  sample_id CHAR(36) NOT NULL,
  temp_c DECIMAL(6,2) NOT NULL,
  humidity DECIMAL(5,2) NOT NULL,
  rssi SMALLINT NOT NULL,
  reported_at TIMESTAMP(3) NOT NULL,
  received_at TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  PRIMARY KEY (id),
  UNIQUE KEY uk_device_sample (device_id, sample_id),
  KEY idx_device_time (device_id, reported_at),
  CONSTRAINT fk_telemetry_device FOREIGN KEY (device_id)
    REFERENCES iot_device (device_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- 请在本地执行时替换下面两个占位符（不要把真实值提交进仓库）：
-- INSERT INTO iot_device (device_id, token_hash, display_name)
-- VALUES ('desk-node-001', UNHEX(SHA2('REPLACE_WITH_RANDOM_DEVICE_TOKEN', 256)), '书桌节点');
--
-- CREATE USER IF NOT EXISTS 'iot_app'@'127.0.0.1'
--   IDENTIFIED BY 'REPLACE_WITH_STRONG_DB_PASSWORD';
-- GRANT SELECT, INSERT, UPDATE ON iot_demo.* TO 'iot_app'@'127.0.0.1';
