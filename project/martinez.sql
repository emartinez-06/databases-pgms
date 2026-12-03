-- Erick Martinez
-- Final Project

-- Creating a user table
CREATE TABLE IF NOT EXISTS users (
  id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(64) NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  UNIQUE KEY uq_users_username (username)
);

-- Starter account: project_demo / BaseballDemo2026!
INSERT INTO users (username, password_hash)
VALUES (
  'project_demo',
  'scrypt:32768:8:1$B68KqNfg9u1Hcpgz$135b99bd729d11ff59478fd42fad2140b973671a445daa6ab83edcf8cd7c6857152d2bdce4dbe225f3873e66070164520b023ae540f98af0d5892fc820d5f31b'
)
ON DUPLICATE KEY UPDATE username = VALUES(username);

CREATE TABLE IF NOT EXISTS franchise_selections (
  id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  franchise_id VARCHAR(3) NOT NULL,
  FOREIGN KEY (user_id) REFERENCES users (id)
);


